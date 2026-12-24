import os
from pathlib import Path

from PySide6.QtWidgets import QFileDialog
from PySide6.QtCore import QStandardPaths


class DirectoryPicker:
    def __init__(self, parent, on_select=None, path=None):
        self.parent = parent
        self.on_select = on_select

        if not path or (path and not os.path.isdir(path)):
            path = QStandardPaths.writableLocation(QStandardPaths.DownloadLocation)

        self.update_paths(path)


    def open(self):
        self.update_paths(
            QFileDialog.getExistingDirectory(
                self.parent,
                caption="Choose a Folder",
                dir=self.path,
                options=QFileDialog.ShowDirsOnly
            )
        )


    def update_paths(self, path):
        if path:
            self.path = path
            path = Path(path)
            
            if path.name:
                name = path.name
            else:
                name = self.path
            
            anchor = f"<a href=\"{path.as_uri()}\">{name}</a>"

            if callable(self.on_select):
                self.on_select(self.path, anchor)