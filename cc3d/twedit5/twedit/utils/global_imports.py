from PyQt6.QtCore import *
from PyQt6.QtGui import *
from PyQt6.QtWidgets import *
from PyQt6.QtNetwork import *
from PyQt6.Qsci import *
from PyQt6.QtPrintSupport import *
from PyQt6 import *


# Compatibility aliases for the unscoped Qt 5 enum names still used by core
# Twedit modules. New code should use the scoped PyQt6 enum names directly.
from PyQt6.QtCore import Qt as _Qt

_qt_enum_aliases = {
    "ALT": _Qt.KeyboardModifier.AltModifier,
    "AlignHCenter": _Qt.AlignmentFlag.AlignHCenter,
    "AlignCenter": _Qt.AlignmentFlag.AlignCenter,
    "AlignLeft": _Qt.AlignmentFlag.AlignLeft,
    "AlignRight": _Qt.AlignmentFlag.AlignRight,
    "AlignTop": _Qt.AlignmentFlag.AlignTop,
    "AlignVCenter": _Qt.AlignmentFlag.AlignVCenter,
    "AltModifier": _Qt.KeyboardModifier.AltModifier,
    "BottomDockWidgetArea": _Qt.DockWidgetArea.BottomDockWidgetArea,
    "LeftDockWidgetArea": _Qt.DockWidgetArea.LeftDockWidgetArea,
    "RightDockWidgetArea": _Qt.DockWidgetArea.RightDockWidgetArea,
    "CaseInsensitive": _Qt.CaseSensitivity.CaseInsensitive,
    "CTRL": _Qt.KeyboardModifier.ControlModifier,
    "ControlModifier": _Qt.KeyboardModifier.ControlModifier,
    "CtrlModifier": _Qt.KeyboardModifier.ControlModifier,
    "DefaultContextMenu": _Qt.ContextMenuPolicy.DefaultContextMenu,
    "Drawer": _Qt.WindowType.Dialog,
    "FramelessWindowHint": _Qt.WindowType.FramelessWindowHint,
    "Horizontal": _Qt.Orientation.Horizontal,
    "Key_Alt": _Qt.Key.Key_Alt,
    "Key_AltGr": _Qt.Key.Key_AltGr,
    "Key_Backspace": _Qt.Key.Key_Backspace,
    "Key_Control": _Qt.Key.Key_Control,
    "Key_Delete": _Qt.Key.Key_Delete,
    "Key_Down": _Qt.Key.Key_Down,
    "Key_End": _Qt.Key.Key_End,
    "Key_Escape": _Qt.Key.Key_Escape,
    "Key_F1": _Qt.Key.Key_F1,
    "Key_F35": _Qt.Key.Key_F35,
    "Key_Home": _Qt.Key.Key_Home,
    "Key_Insert": _Qt.Key.Key_Insert,
    "Key_Left": _Qt.Key.Key_Left,
    "Key_Meta": _Qt.Key.Key_Meta,
    "Key_PageDown": _Qt.Key.Key_PageDown,
    "Key_PageUp": _Qt.Key.Key_PageUp,
    "Key_Pause": _Qt.Key.Key_Pause,
    "Key_Print": _Qt.Key.Key_Print,
    "Key_Return": _Qt.Key.Key_Return,
    "Key_Right": _Qt.Key.Key_Right,
    "Key_ScrollLock": _Qt.Key.Key_ScrollLock,
    "Key_Shift": _Qt.Key.Key_Shift,
    "Key_Space": _Qt.Key.Key_Space,
    "Key_Up": _Qt.Key.Key_Up,
    "MetaModifier": _Qt.KeyboardModifier.MetaModifier,
    "META": _Qt.KeyboardModifier.MetaModifier,
    "MouseFocusReason": _Qt.FocusReason.MouseFocusReason,
    "NoFocus": _Qt.FocusPolicy.NoFocus,
    "Popup": _Qt.WindowType.Popup,
    "RichText": _Qt.TextFormat.RichText,
    "ScrollBarAlwaysOff": _Qt.ScrollBarPolicy.ScrollBarAlwaysOff,
    "ScrollBarAlwaysOn": _Qt.ScrollBarPolicy.ScrollBarAlwaysOn,
    "ScrollBarAsNeeded": _Qt.ScrollBarPolicy.ScrollBarAsNeeded,
    "SHIFT": _Qt.KeyboardModifier.ShiftModifier,
    "ShiftModifier": _Qt.KeyboardModifier.ShiftModifier,
    "SubWindow": _Qt.WindowType.SubWindow,
    "TextSelectableByMouse": _Qt.TextInteractionFlag.TextSelectableByMouse,
    "Tool": _Qt.WindowType.Tool,
    "ToolTip": _Qt.WindowType.ToolTip,
    "Vertical": _Qt.Orientation.Vertical,
    "WaitCursor": _Qt.CursorShape.WaitCursor,
    "WA_ShowWithoutActivating": _Qt.WidgetAttribute.WA_ShowWithoutActivating,
    "WindowModal": _Qt.WindowModality.WindowModal,
    "WindowStaysOnTopHint": _Qt.WindowType.WindowStaysOnTopHint,
    "WindowSystemMenuHint": _Qt.WindowType.WindowSystemMenuHint,
    "Checked": _Qt.CheckState.Checked,
    "Unchecked": _Qt.CheckState.Unchecked,
    "CheckStateRole": _Qt.ItemDataRole.CheckStateRole,
    "black": _Qt.GlobalColor.black,
}

for _name, _value in _qt_enum_aliases.items():
    setattr(_Qt, _name, _value)

_message_box_aliases = {
    "AcceptRole": QMessageBox.ButtonRole.AcceptRole,
    "ActionRole": QMessageBox.ButtonRole.ActionRole,
    "Cancel": QMessageBox.StandardButton.Cancel,
    "Discard": QMessageBox.StandardButton.Discard,
    "No": QMessageBox.StandardButton.No,
    "Ok": QMessageBox.StandardButton.Ok,
    "Question": QMessageBox.Icon.Question,
    "Save": QMessageBox.StandardButton.Save,
    "Warning": QMessageBox.Icon.Warning,
    "Yes": QMessageBox.StandardButton.Yes,
}

for _name, _value in _message_box_aliases.items():
    setattr(QMessageBox, _name, _value)

QDialog.Accepted = QDialog.DialogCode.Accepted
QDialog.Rejected = QDialog.DialogCode.Rejected
QDialog.exec_ = QDialog.exec
QMessageBox.exec_ = QMessageBox.exec
QDialogButtonBox.Ok = QDialogButtonBox.StandardButton.Ok
QDialogButtonBox.Cancel = QDialogButtonBox.StandardButton.Cancel
QDialogButtonBox.ActionRole = QDialogButtonBox.ButtonRole.ActionRole
QDialogButtonBox.DestructiveRole = QDialogButtonBox.ButtonRole.DestructiveRole
QBoxLayout.TopToBottom = QBoxLayout.Direction.TopToBottom
QBoxLayout.LeftToRight = QBoxLayout.Direction.LeftToRight
QFileDialog.DontConfirmOverwrite = QFileDialog.Option.DontConfirmOverwrite
QSizePolicy.Fixed = QSizePolicy.Policy.Fixed
QSizePolicy.Minimum = QSizePolicy.Policy.Minimum
QSizePolicy.Expanding = QSizePolicy.Policy.Expanding
QComboBox.AdjustToContentsOnFirstShow = QComboBox.SizeAdjustPolicy.AdjustToContentsOnFirstShow
QAbstractItemView.ExtendedSelection = QAbstractItemView.SelectionMode.ExtendedSelection
QAbstractItemView.SingleSelection = QAbstractItemView.SelectionMode.SingleSelection
QAbstractItemView.NoSelection = QAbstractItemView.SelectionMode.NoSelection
QHeaderView.Stretch = QHeaderView.ResizeMode.Stretch
QWizard.ClassicStyle = QWizard.WizardStyle.ClassicStyle
QWizard.ModernStyle = QWizard.WizardStyle.ModernStyle
QWizard.AeroStyle = QWizard.WizardStyle.AeroStyle
QWizard.MacStyle = QWizard.WizardStyle.MacStyle
QWizard.NoBackButtonOnStartPage = QWizard.WizardOption.NoBackButtonOnStartPage
QWizard.FinishButton = QWizard.WizardButton.FinishButton
QWizard.NextButton = QWizard.WizardButton.NextButton
QFrame.HLine = QFrame.Shape.HLine
QFrame.VLine = QFrame.Shape.VLine
QFrame.Sunken = QFrame.Shadow.Sunken
QSettings.IniFormat = QSettings.Format.IniFormat
QSettings.NativeFormat = QSettings.Format.NativeFormat
QSettings.UserScope = QSettings.Scope.UserScope
QFont.Bold = QFont.Weight.Bold
QPalette.Base = QPalette.ColorRole.Base
Qt.ItemIsEditable = Qt.ItemFlag.ItemIsEditable
QKeySequence.New = QKeySequence.StandardKey.New
QKeySequence.Open = QKeySequence.StandardKey.Open
QKeySequence.Save = QKeySequence.StandardKey.Save
QKeySequence.SaveAs = QKeySequence.StandardKey.SaveAs
QKeySequence.Cut = QKeySequence.StandardKey.Cut
QKeySequence.Copy = QKeySequence.StandardKey.Copy
QKeySequence.Paste = QKeySequence.StandardKey.Paste
QKeySequence.NativeText = QKeySequence.SequenceFormat.NativeText
QtWidgets.QAction = QtGui.QAction
QIODevice.ReadOnly = QIODevice.OpenModeFlag.ReadOnly
QIODevice.ReadWrite = QIODevice.OpenModeFlag.ReadWrite
QIODevice.WriteOnly = QIODevice.OpenModeFlag.WriteOnly
QEvent.FocusIn = QEvent.Type.FocusIn
QEvent.ActivationChange = QEvent.Type.ActivationChange
QsciScintilla.BoxedTreeFoldStyle = QsciScintilla.FoldStyle.BoxedTreeFoldStyle
QsciScintilla.NoFoldStyle = QsciScintilla.FoldStyle.NoFoldStyle
QsciScintilla.EolUnix = QsciScintilla.EolMode.EolUnix
QsciScintilla.EolWindows = QsciScintilla.EolMode.EolWindows
QsciScintilla.EolMac = QsciScintilla.EolMode.EolMac
QsciScintilla.SCWS_INVISIBLE = QsciScintilla.WhitespaceVisibility.WsInvisible
QsciScintilla.SCWS_VISIBLEALWAYS = QsciScintilla.WhitespaceVisibility.WsVisible
QsciScintilla.AcsNone = QsciScintilla.AutoCompletionSource.AcsNone
QsciScintilla.AcsAll = QsciScintilla.AutoCompletionSource.AcsAll
QsciScintilla.AcsDocument = QsciScintilla.AutoCompletionSource.AcsDocument
QsciScintilla.WrapNone = QsciScintilla.WrapMode.WrapNone
QsciScintilla.WrapWord = QsciScintilla.WrapMode.WrapWord
QsciScintilla.WrapCharacter = QsciScintilla.WrapMode.WrapCharacter
QsciScintilla.WrapWhitespace = QsciScintilla.WrapMode.WrapWhitespace
QsciScintilla.WrapFlagNone = QsciScintilla.WrapVisualFlag.WrapFlagNone
QsciScintilla.WrapFlagByText = QsciScintilla.WrapVisualFlag.WrapFlagByText
QsciScintilla.WrapFlagByBorder = QsciScintilla.WrapVisualFlag.WrapFlagByBorder
QsciScintilla.WrapFlagInMargin = QsciScintilla.WrapVisualFlag.WrapFlagInMargin
QStyle.SP_MessageBoxCritical = QStyle.StandardPixmap.SP_MessageBoxCritical
from os.path import *
import os

import sys

import time

# from os.path import *
