"""Dialogs used when removing CC3D project resources."""

from html import escape

from PyQt6 import QtWidgets
from PyQt6.QtCore import pyqtSignal


class RemoveSelectedItemsDialog(QtWidgets.QDialog):
    """Ask whether selected project resources should also be deleted on disk."""

    def __init__(self, resource_names, recursive_directories=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Remove Selected Items?")
        self.setMinimumWidth(460)

        recursive_directories = recursive_directories or []
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 14)
        layout.setSpacing(12)

        prompt_label = QtWidgets.QLabel("Remove selected items from the project?")
        prompt_label.setWordWrap(True)
        prompt_label.setStyleSheet("font-size: 13px; font-weight: bold;")
        layout.addWidget(prompt_label)

        detail_label = QtWidgets.QLabel("Files will remain on disk unless deletion is selected.")
        detail_label.setWordWrap(True)
        layout.addWidget(detail_label)

        resource_summary = QtWidgets.QLabel(self._resource_summary(resource_names))
        resource_summary.setWordWrap(True)
        resource_summary.setMinimumHeight(36)
        resource_summary.setStyleSheet(
            "QLabel { background-color: #f5f5f5; border: 1px solid #d0d0d0; padding: 8px; }"
        )
        layout.addWidget(resource_summary)

        self.delete_checkbox = QtWidgets.QCheckBox("Delete resource from disk.")
        layout.addWidget(self.delete_checkbox)

        recursive_warning = None
        if recursive_directories:
            recursive_warning = QtWidgets.QLabel(
                "Deleting from disk will recursively remove the steppable folder(s), "
                "including nested source folders, DLLs, and compilation artifacts."
            )
            recursive_warning.setWordWrap(True)
            recursive_warning.setStyleSheet("color: #b00020; font-weight: bold;")
            recursive_warning.setVisible(False)
            layout.addWidget(recursive_warning)

        warning_label = QtWidgets.QLabel()
        warning_label.setWordWrap(True)
        warning_label.setMinimumHeight(38)
        warning_label.setStyleSheet("color: #b00020; font-weight: bold;")
        warning_label.setVisible(False)
        layout.addWidget(warning_label)

        if len(resource_names) == 1:
            warning_text = "Warning: %s will be deleted from disk." % resource_names[0]
        elif len(resource_names) > 1:
            warning_text = "Warning: %s resources will be deleted from disk." % len(resource_names)
        else:
            warning_text = "Warning: selected resource files will be deleted from disk."

        def update_warning(checked):
            warning_label.setText(warning_text)
            warning_label.setVisible(checked)
            if recursive_warning is not None:
                recursive_warning.setVisible(checked)

        self.delete_checkbox.toggled.connect(update_warning)

        buttons = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.StandardButton.Ok |
            QtWidgets.QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    @staticmethod
    def _resource_summary(resource_names):
        if len(resource_names) == 1:
            return "Selected resource: %s" % resource_names[0]
        if len(resource_names) > 1:
            preview = ", ".join(resource_names[:3])
            if len(resource_names) > 3:
                preview += ", ..."
            return "Selected resources: %s" % preview
        return "Selected resources will be removed."

    def selected_delete_from_disk(self):
        return self.delete_checkbox.isChecked()


class RecursiveSteppableDeletionDialog(QtWidgets.QDialog):
    """Confirm recursive deletion of one or more C++ steppable folders."""

    deleteRequested = pyqtSignal()

    def __init__(self, directories, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Delete Entire Steppable Folder?")
        self.setMinimumSize(560, 360)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 14)
        layout.setSpacing(12)

        self.title = QtWidgets.QLabel(
            "The following C++ steppable folder(s) will be deleted recursively:"
        )
        self.title.setStyleSheet("font-size: 14px; font-weight: bold;")
        self.title.setWordWrap(True)
        layout.addWidget(self.title)

        folder_list = "".join("<li>%s</li>" % escape(directory) for directory in directories)
        self.details = QtWidgets.QTextEdit()
        self.details.setReadOnly(True)
        self.details.setAcceptRichText(False)
        self.details.setHtml(
            "<p><b>Folders:</b></p>"
            "<ul>%s</ul>"
            "<p><b>Warning:</b> this includes nested source folders, DLLs, "
            "and compilation artifacts such as <code>.cc3d-build</code>.</p>" % folder_list
        )
        self.details.setStyleSheet(
            "QTextEdit { background-color: #f7f7f7; border: 1px solid #c8c8c8; padding: 6px; }"
        )
        layout.addWidget(self.details, 1)

        buttons = QtWidgets.QDialogButtonBox()
        self.delete_button = buttons.addButton(
            "Delete Folder(s)", QtWidgets.QDialogButtonBox.ButtonRole.DestructiveRole
        )
        self.cancel_button = buttons.addButton(QtWidgets.QDialogButtonBox.StandardButton.Cancel)
        self.delete_button.clicked.connect(self._handle_delete_clicked)
        self.cancel_button.clicked.connect(self.reject)
        layout.addWidget(buttons)

        self._deletion_complete = False
        self.open_checkbox = QtWidgets.QCheckBox(
            "Open Main Python Script after closing", self
        )
        self.open_checkbox.setVisible(False)
        layout.insertWidget(layout.count() - 1, self.open_checkbox)

    def _handle_delete_clicked(self, _checked=False):
        if self._deletion_complete:
            self.accept()
        else:
            self.deleteRequested.emit()

    def show_registration_warning(self, details, main_script_path):
        """Replace the confirmation page with the post-deletion warning."""
        self.setWindowTitle("Steppable Registration Not Changed")
        self.title.setText(
            "The following steppable resource(s) were removed, but their "
            "registration in the main Python script was not changed:"
        )
        self.details.setHtml(
            "<p><b>%s</b></p>"
            "<p><b>Registration file:</b><br>%s</p>"
            "<p>Please remove the corresponding registration manually.</p>"
            % ("<br>".join(escape(detail) for detail in details),
               escape(main_script_path or "<main Python script not found>"))
        )
        self.delete_button.setText("Close")
        self.open_checkbox.setVisible(bool(main_script_path))
        self.cancel_button.setVisible(False)
        self._deletion_complete = True

    def should_open_main_script(self):
        return self.open_checkbox.isChecked()
