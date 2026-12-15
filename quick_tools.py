"""
Quick Tools - a basic 3ds Max Python plugin with a Qt GUI.

Features
  * Create primitives (Box, Sphere, Cylinder, Teapot) in a row, with size,
    count, spacing and wire color.
  * Rename the current selection with a prefix + number.
  * Give the selected objects random wire colors.
  * Center the selection at the world origin.

Works in 3ds Max 2022+ (PySide2) and 3ds Max 2025+ (PySide6).

Run it once from:  Scripting > Run Script...  (pick this file)
or install the toolbar/menu button with install_quick_tools.ms.
"""

import random

import pymxs
from pymxs import runtime as rt

try:  # 3ds Max 2025 and later
    from PySide6 import QtCore, QtGui, QtWidgets
except ImportError:  # 3ds Max 2022 - 2024
    from PySide2 import QtCore, QtGui, QtWidgets

try:
    import qtmax

    def _max_main_window():
        return qtmax.GetQMaxMainWindow()
except ImportError:  # very old versions
    def _max_main_window():
        return None


PRIMITIVES = ["Box", "Sphere", "Cylinder", "Teapot"]
WINDOW_OBJECT_NAME = "QuickToolsDialog"


def _make_primitive(kind, size, position, color):
    """Create one primitive node of the given kind and return it."""
    pos = rt.Point3(*position)
    if kind == "Box":
        node = rt.Box(length=size, width=size, height=size, pos=pos)
    elif kind == "Sphere":
        node = rt.Sphere(radius=size / 2.0, pos=pos)
    elif kind == "Cylinder":
        node = rt.Cylinder(radius=size / 2.0, height=size, pos=pos)
    else:
        node = rt.Teapot(radius=size / 2.0, pos=pos)
    node.wirecolor = rt.Color(color.red(), color.green(), color.blue())
    return node


class QuickToolsDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super(QuickToolsDialog, self).__init__(parent)
        self.setObjectName(WINDOW_OBJECT_NAME)
        self.setWindowTitle("Quick Tools")
        self.setWindowFlags(self.windowFlags() | QtCore.Qt.Tool)
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)
        self.setMinimumWidth(280)

        self._color = QtGui.QColor(80, 160, 255)
        self._build_ui()

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        layout = QtWidgets.QVBoxLayout(self)

        # --- Create group
        create_box = QtWidgets.QGroupBox("Create Objects")
        form = QtWidgets.QFormLayout(create_box)

        self.type_combo = QtWidgets.QComboBox()
        self.type_combo.addItems(PRIMITIVES)

        self.size_spin = QtWidgets.QDoubleSpinBox()
        self.size_spin.setRange(0.1, 10000.0)
        self.size_spin.setValue(20.0)

        self.count_spin = QtWidgets.QSpinBox()
        self.count_spin.setRange(1, 1000)
        self.count_spin.setValue(5)

        self.spacing_spin = QtWidgets.QDoubleSpinBox()
        self.spacing_spin.setRange(0.0, 10000.0)
        self.spacing_spin.setValue(10.0)

        self.color_btn = QtWidgets.QPushButton()
        self.color_btn.setFixedHeight(22)
        self.color_btn.clicked.connect(self._pick_color)
        self._update_color_button()

        create_btn = QtWidgets.QPushButton("Create")
        create_btn.clicked.connect(self.create_objects)

        form.addRow("Type:", self.type_combo)
        form.addRow("Size:", self.size_spin)
        form.addRow("Count:", self.count_spin)
        form.addRow("Spacing:", self.spacing_spin)
        form.addRow("Color:", self.color_btn)
        form.addRow(create_btn)
        layout.addWidget(create_box)

        # --- Selection group
        sel_box = QtWidgets.QGroupBox("Selection")
        sel_layout = QtWidgets.QVBoxLayout(sel_box)

        rename_row = QtWidgets.QHBoxLayout()
        self.prefix_edit = QtWidgets.QLineEdit("Object_")
        rename_btn = QtWidgets.QPushButton("Rename")
        rename_btn.clicked.connect(self.rename_selection)
        rename_row.addWidget(self.prefix_edit)
        rename_row.addWidget(rename_btn)
        sel_layout.addLayout(rename_row)

        color_btn = QtWidgets.QPushButton("Random Wire Colors")
        color_btn.clicked.connect(self.randomize_colors)
        sel_layout.addWidget(color_btn)

        center_btn = QtWidgets.QPushButton("Center at Origin")
        center_btn.clicked.connect(self.center_selection)
        sel_layout.addWidget(center_btn)
        layout.addWidget(sel_box)

        # --- Status line
        self.status = QtWidgets.QLabel("Ready.")
        self.status.setStyleSheet("color: gray;")
        layout.addWidget(self.status)
        layout.addStretch()

    def _update_color_button(self):
        self.color_btn.setStyleSheet(
            "background-color: %s; border: 1px solid #222;" % self._color.name()
        )

    def _pick_color(self):
        color = QtWidgets.QColorDialog.getColor(self._color, self, "Wire Color")
        if color.isValid():
            self._color = color
            self._update_color_button()

    def _report(self, text):
        self.status.setText(text)
        print("[Quick Tools] " + text)

    @staticmethod
    def _selected_nodes():
        return list(rt.getCurrentSelection())

    # ------------------------------------------------------------- actions
    def create_objects(self):
        kind = self.type_combo.currentText()
        size = self.size_spin.value()
        count = self.count_spin.value()
        step = size + self.spacing_spin.value()

        with pymxs.undo(True, "Quick Tools: Create"):
            nodes = [
                _make_primitive(kind, size, (i * step, 0.0, 0.0), self._color)
                for i in range(count)
            ]
            rt.select(nodes)
        rt.redrawViews()
        self._report("Created %d %s object(s)." % (count, kind))

    def rename_selection(self):
        nodes = self._selected_nodes()
        if not nodes:
            self._report("Nothing selected.")
            return
        prefix = self.prefix_edit.text() or "Object_"
        with pymxs.undo(True, "Quick Tools: Rename"):
            for i, node in enumerate(nodes, start=1):
                node.name = "%s%03d" % (prefix, i)
        self._report("Renamed %d object(s)." % len(nodes))

    def randomize_colors(self):
        nodes = self._selected_nodes()
        if not nodes:
            self._report("Nothing selected.")
            return
        with pymxs.undo(True, "Quick Tools: Random Colors"):
            for node in nodes:
                node.wirecolor = rt.Color(
                    random.randint(0, 255),
                    random.randint(0, 255),
                    random.randint(0, 255),
                )
        rt.redrawViews()
        self._report("Recolored %d object(s)." % len(nodes))

    def center_selection(self):
        nodes = self._selected_nodes()
        if not nodes:
            self._report("Nothing selected.")
            return
        with pymxs.undo(True, "Quick Tools: Center"):
            center = rt.selection.center
            offset = rt.Point3(-center.x, -center.y, -center.z)
            for node in nodes:
                node.pos = node.pos + offset
        rt.redrawViews()
        self._report("Moved %d object(s) to origin." % len(nodes))


def show():
    """Open the dialog, closing any copy that is already open."""
    main = _max_main_window()
    if main is not None:
        for widget in main.findChildren(QtWidgets.QDialog, WINDOW_OBJECT_NAME):
            widget.close()
    dialog = QuickToolsDialog(parent=main)
    dialog.show()
    return dialog


if __name__ == "__main__":
    show()
