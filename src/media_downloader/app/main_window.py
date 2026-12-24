from concurrent.futures import ThreadPoolExecutor

from PySide6.QtCore import QSettings, QByteArray, QDate
from PySide6.QtWidgets import QMainWindow, QWidget
from PySide6.QtGui import QIcon, QKeySequence, QShortcut

from ..ui import Ui_MainWindow, Ui_TabButtons
from .config import Config
from .tab import Tab
from .about_dialog import AboutDialog
from .donation_prompt import DonationPrompt


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.connect_signals_and_slots()
        
        self.settings = QSettings()
        self.executor = ThreadPoolExecutor()
        
        self.create_new_tab()
        self.read_settings()
    

    def read_settings(self):
        geometry = self.settings.value("geometry", QByteArray())
        if not geometry.isEmpty():
            self.restoreGeometry(geometry)
    

    def write_settings(self):
        self.settings.setValue("geometry", self.saveGeometry())
        current_tab = self.ui.tabWidget.currentWidget()
        self.settings.setValue("download_dir", current_tab.directory_picker.path)
        self.settings.setValue("include_id_in_filename", current_tab.ui.includeIdInFilenameCheckBox.isChecked())
        self.settings.setValue("embed_subtitles", current_tab.ui.embedSubtitlesCheckBox.isChecked())
        self.settings.setValue("crop_thumbnails", current_tab.ui.cropThumbnailsCheckBox.isChecked())

        _format = current_tab.ui.formatComboBox.currentData()
        self.settings.setValue("format", _format)

        if subtitle_lang := current_tab.ui.subtitlesComboBox.currentData():
            self.settings.setValue("subtitle_lang", subtitle_lang)
            
        if current_tab.preferred_quality_selected:
            match _format:
                case "video":
                    self.settings.setValue("video_quality", current_tab.ui.qualityComboBox.currentData())
                case "audio":
                    self.settings.setValue("audio_quality", current_tab.ui.qualityComboBox.currentData())

        current_date = QDate.currentDate()
        first_opened = self.settings.value("first_opened", type=QDate)
        if not first_opened or not first_opened.isValid():
            first_opened = current_date
            self.settings.setValue("first_opened", first_opened)

        open_count = self.settings.value("open_count", 0, type=int) + 1
        if open_count <= 5:
            self.settings.setValue("open_count", open_count)
        elif (
            current_date.month() == 12
            and first_opened.daysTo(current_date) > 13
            and self.settings.value("donation_prompt_shown_in", -1, type=int) != current_date.year()
        ):
            DonationPrompt(self).exec()
            self.settings.setValue("donation_prompt_shown_in", current_date.year())


    def closeEvent(self, event):
        for i in range(self.ui.tabWidget.count()):
            self.ui.tabWidget.widget(i).destroy()
        self.executor.shutdown(wait=False)
        self.write_settings()
        event.accept()


    def setup_ui(self):
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        
        self.about_dialog = AboutDialog(self)

        self.tab_button_layout = QWidget()
        self.tab_buttons = Ui_TabButtons()
        self.tab_buttons.setupUi(self.tab_button_layout)
        self.ui.tabWidget.setCornerWidget(self.tab_button_layout)

        for i in range(1, 10):
            QShortcut(QKeySequence(f"Alt+{i}"), self).activated.connect(lambda i=i: self.switch_tab(i - 1))
        QShortcut(QKeySequence("Alt+0"), self).activated.connect(lambda: self.switch_tab(9))
        QShortcut(QKeySequence("Ctrl+PgUp"), self).activated.connect(lambda: self.switch_tab(offset=-1))
        QShortcut(QKeySequence("Ctrl+PgDown"), self).activated.connect(lambda: self.switch_tab(offset=1))
        QShortcut(QKeySequence("Ctrl+w"), self).activated.connect(self.close_tab)


    def connect_signals_and_slots(self):
        self.tab_buttons.aboutButton.clicked.connect(self.about_dialog.exec)
        self.tab_buttons.newTabButton.clicked.connect(self.create_new_tab)
        self.ui.tabWidget.tabCloseRequested.connect(self.close_tab)
    

    def create_new_tab(self):
        tabs_exist = self.ui.tabWidget.count()

        if tabs_exist:
            current_tab = self.ui.tabWidget.currentWidget()
            download_dir = current_tab.directory_picker.path
            include_id_in_filename = current_tab.ui.includeIdInFilenameCheckBox.isChecked()
            embed_subtitles = current_tab.ui.embedSubtitlesCheckBox.isChecked()
            crop_thumbnails = current_tab.ui.cropThumbnailsCheckBox.isChecked()
            _format = current_tab.ui.formatComboBox.currentData()

            if current_tab.preferred_quality_selected:
                quality = current_tab.ui.qualityComboBox.currentData()
            else:
                quality = None
        else:
            download_dir = self.settings.value("download_dir")
            include_id_in_filename = self.settings.value("include_id_in_filename", True, type=bool)
            embed_subtitles = self.settings.value("embed_subtitles", True, type=bool)
            crop_thumbnails = self.settings.value("crop_thumbnails", False, type=bool)
            _format = self.settings.value("format", "video").lower()
            quality = None
            
        if quality is None:
            match _format:
                case "video":
                    quality = self.settings.value("video_quality", 1440, type=int)
                case "audio":
                    quality = self.settings.value("audio_quality", 0, type=int)

        new_tab = Tab(self, download_dir, _format)
        new_tab.ui.includeIdInFilenameCheckBox.setChecked(include_id_in_filename)
        new_tab.ui.embedSubtitlesCheckBox.setChecked(embed_subtitles)
        new_tab.ui.cropThumbnailsCheckBox.setChecked(crop_thumbnails)
        new_tab.ui.formatComboBox.setCurrentIndex(
            new_tab.ui.formatComboBox.findData(_format)
        )
        new_tab.ui.qualityComboBox.setCurrentIndex(
            new_tab.ui.qualityComboBox.findData(quality)
        )

        self.ui.tabWidget.setCurrentIndex(
            self.ui.tabWidget.addTab(new_tab, Config.EMPTY_TAB_TITLE)
        )
    

    def close_tab(self, index=None):
        if self.ui.tabWidget.count() == 1:
            self.close()
            return
        if index is None:
            index = self.ui.tabWidget.currentIndex()
        tab_object = self.ui.tabWidget.widget(index)
        
        self.ui.tabWidget.removeTab(index)
        tab_object.destroy()


    def update_tab(self, index, status=None, progress=None):
        if status is None:
            self.ui.tabWidget.setTabText(index, Config.EMPTY_TAB_TITLE)
            self.ui.tabWidget.setTabIcon(index, QIcon())
        else:
            if progress and len(progress) == 2:
                progress_text = f" {progress[0]}/{progress[1]}"
            else:
                progress_text = ""

            text = f"{Config.TAB_TITLES[status]}{progress_text}"
            self.ui.tabWidget.setTabText(index, text)
            self.ui.tabWidget.setTabIcon(index, Config.STATUS_LABEL_ICONS[status])
    

    def switch_tab(self, index=None, offset=None):
        if index is not None:
            self.ui.tabWidget.setCurrentIndex(index)
        elif offset:           
            self.ui.tabWidget.setCurrentIndex(
                self.ui.tabWidget.currentIndex() + offset
            )
