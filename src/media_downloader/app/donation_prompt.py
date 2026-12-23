from PySide6.QtWidgets import QDialog
from PySide6.QtGui import QDesktopServices
from PySide6.QtCore import QTimer

from ..ui import Ui_DonationPrompt


class DonationPrompt(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.ui = Ui_DonationPrompt()
        self.ui.setupUi(self)

        self.ui.donatePushButton.clicked.connect(self.donate)
        self.ui.dismissPushButton.clicked.connect(self.close)


    def donate(self):
        QDesktopServices.openUrl("https://downloader.markopejic.com/donate")
        QTimer.singleShot(1, self.close)