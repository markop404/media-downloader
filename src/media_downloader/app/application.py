import platform
import sys
import os

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon, QGuiApplication, Qt
from PySide6.QtCore import QStandardPaths
from PySide6.QtNetwork import QLocalServer, QLocalSocket

from .main_window import MainWindow
from ..yt_dlp_update_service import YtDlpUpdateService
from .config import Config


class Application(QApplication):
    def __init__(self):
        super().__init__([])

        socket = QLocalSocket()
        socket.connectToServer(Config.APP_ID)
        if socket.waitForConnected(500):
            socket.disconnectFromServer()
            sys.exit(0)

        self.server = QLocalServer()
        self.server.newConnection.connect(self.handle_new_connection)
        self.server.listen(Config.APP_ID)

        self.setOrganizationName(Config.APP_AUTHOR)
        self.setOrganizationDomain(Config.APP_AUTHOR_DOMAIN)
        self.setDesktopFileName(Config.APP_ID)
        self.setApplicationName(Config.APP_NAME)
        self.setApplicationDisplayName(Config.APP_DISPLAY_NAME)
        self.setWindowIcon(QIcon(":icon.png"))

        self.updater = YtDlpUpdateService(
            QStandardPaths.writableLocation(
                QStandardPaths.AppLocalDataLocation
            )
        )
        self.updater.start_update()

        match platform.system():
            case "Linux":
                if os.environ.get("XDG_CURRENT_DESKTOP", "") == "GNOME":
                    match QGuiApplication.styleHints().colorScheme():
                        case Qt.ColorScheme.Dark:
                            QIcon.setThemeName("breeze-dark")
                            self.setStyle("Adwaita-dark")
                        case Qt.ColorScheme.Light:
                            QIcon.setThemeName("breeze")
                            self.setStyle("Adwaita")
            case "Windows":
                self.setStyle("Fusion")
            case "Darwin":
                self.setStyle("Fusion")

        self.main_window = MainWindow()
        self.main_window.show()
    

    def handle_new_connection(self):
        self.server.nextPendingConnection()

        self.main_window.showNormal()
        self.main_window.raise_()
        self.main_window.activateWindow()