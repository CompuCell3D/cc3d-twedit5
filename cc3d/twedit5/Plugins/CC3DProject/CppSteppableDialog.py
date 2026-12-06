from cc3d.twedit5.twedit.utils.global_imports import *

from . import ui_cppsteppabledlg


class CppSteppableDialog(QDialog, ui_cppsteppabledlg.Ui_CppSteppableDialog):
    """Dialog for choosing the C++ steppable name, folder, and template."""

    def __init__(self, parent=None, template_options=(), default_folder="Native"):
        super().__init__(parent)
        self.setupUi(self)
        self.subfolderEdit.setText(default_folder)
        self.templateCombo.addItems(list(template_options))
        self.steppableNameEdit.setFocus()
