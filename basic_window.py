import pymxs
from pymxs import runtime as rt

from PySide6 import QtCore, QtGui, QtWidgets

import qtmax

def _max_main_window():
    return qtmax.GetQMaxMainWindow()

# Pick a existing object in the scene and return its name.
def _pick_object():
    obj = rt.pickObject()
    if obj is not None:
        return obj.name
    return None

class RoofDesigner(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super(RoofDesigner, self).__init__(parent)
        self.setWindowTitle("Roof Designer")
        self.setWindowFlags(self.windowFlags() | QtCore.Qt.Tool)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.setMinimumWidth(300)

        self._build_ui()

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        layout = QtWidgets.QVBoxLayout(self)

        # Add a button to pick an object
        self.pick_button = QtWidgets.QPushButton("Pick Object")
        self.pick_button.clicked.connect(self.on_pick_object)
        layout.addWidget(self.pick_button)

        # Add a label to display the picked object's name
        self.object_label = QtWidgets.QLabel("No object picked.")
        layout.addWidget(self.object_label)

    def on_pick_object(self):
        obj_name = _pick_object()
        if obj_name:
            self.object_label.setText(f"Picked Object: {obj_name}")
        else:
            self.object_label.setText("No object picked.")

def show():
    """Open the dialog, closing any copy that is already open."""
    main = _max_main_window()
    if main is not None:
        for widget in main.findChildren(QtWidgets.QDialog, "Roof Designer"):
            widget.close()
    dialog = RoofDesigner(parent=main)
    dialog.show()
    return dialog


if __name__ == "__main__":
    show()