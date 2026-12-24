from PySide6.QtWidgets import QWidget, QApplication
from PySide6.QtCore import QSize, QLocale, QTimer
from PySide6.QtGui import QPixmap, QKeySequence, QShortcut

from .config import Config
from .directory_picker import DirectoryPicker
from ..ui import Ui_Tab
from ..downloader import Downloader


class Tab(QWidget):
    def __init__(self, parent, download_dir, _format):
        super().__init__()
        self.setup_vars(parent)
        self.setup_ui(_format)
        self.directory_picker = DirectoryPicker(
            parent,
            on_select=self.update_download_directory_indicators,
            path=download_dir
        )
        self.connect_signals_and_slots()
        self.downloader = Downloader(
            download_progress_hook=self.download_progress_hook,
            url_downloaded_hook=self.url_downloaded_hook,
            url_extracted_hook=lambda
                processed_url_count,
                total_url_count:
                    self.url_extracted_hook(
                        Config.Status.EXTRACTING_URLS,
                        processed_url_count,
                        total_url_count
                    ),
            url_fetched_hook=lambda
                processed_url_count,
                total_url_count:
                    self.url_extracted_hook(
                        Config.Status.PULLING_DATA,
                        processed_url_count,
                        total_url_count
                    ),
            conversion_progress_hook=self.conversion_progress_hook,
            import_lock=QApplication.instance().updater.LOCK
        )


    def setup_ui(self, _format):
        self.ui = Ui_Tab()
        self.ui.setupUi(self)

        QShortcut(QKeySequence("Alt+f"), self).activated.connect(
            lambda: self.show_combobox_popup(self.ui.formatComboBox)
        )
        QShortcut(QKeySequence("Alt+q"), self).activated.connect(
            lambda: self.show_combobox_popup(self.ui.qualityComboBox)
        )
        QShortcut(QKeySequence("Alt+s"), self).activated.connect(
            lambda: self.show_combobox_popup(self.ui.subtitlesComboBox)
        )
        
        for data, value in Config.DEFAULT_QUALITIES[_format].items():
            self.ui.qualityComboBox.addItem(value, data)
        for data, value in Config.FORMATS.items():
            self.ui.formatComboBox.addItem(value, data)


    def setup_vars(self, parent):
        self.parent = parent
        self.thread_future = None
        self.cancel_progress = False
        self.preferred_quality_selected = True
        self.last_used_subtitle_lang = ""
        self.last_used_quality = {
            True: {"audio": None, "video": None},
            False: {"audio": None, "video": None}
        }
    

    def connect_signals_and_slots(self):
        self.ui.dataPullButton.clicked.connect(self.start_data_pull)
        self.ui.downloadButton.clicked.connect(self.start_download)
        self.ui.setDownloadFolderButton.clicked.connect(self.directory_picker.open)
        self.ui.formatComboBox.activated.connect(
            lambda: self.show_new_qualities(only_format_change=True)
        )
        self.ui.urlEntry.textChanged.connect(self.on_url_change)
        self.ui.qualityComboBox.activated.connect(self.update_last_used_quality)
        self.ui.subtitlesComboBox.activated.connect(self.update_last_used_subtitle_lang)


    def update_status_indicators(self, status=None, progress=(), percentage=None):
        tab_index = self.parent.ui.tabWidget.indexOf(self)
        if status is None:
            self.ui.statusLabel.setText("")
            self.ui.progressBar.setValue(0)
            self.parent.update_tab(tab_index)
            self.ui.statusIconLabel.setPixmap(QPixmap())
        else:
            if len(progress) == 2:
                progress_text = f" {progress[0]}/{progress[1]}"
            else:
                progress_text = ""

            self.ui.statusLabel.setText(f"{Config.STATUS_LABEL_TEXT[status]}{progress_text}")
            if percentage is not None:
                self.ui.progressBar.setValue(percentage)
            self.parent.update_tab(tab_index, status, progress)
            self.ui.statusIconLabel.setPixmap(Config.STATUS_LABEL_ICONS[status].pixmap(QSize(28, 28)))


    def update_download_directory_indicators(self, path, anchor):
        self.ui.downloadFolderIndicatorLabel.setText(anchor)
        self.ui.downloadFolderIndicatorLabel.setToolTip(path)        
    

    def prep_thread_exit(self, status=None, percentage=0):
        self.run_in_gui_thread(lambda: self.restore_widgets_to_normal(status, percentage))
        self.cancel_progress = False
        self.thread_future = None
    

    def restore_widgets_to_normal(self, status, percentage):
        self.ui.urlEntry.setReadOnly(False)
        self.ui.formatComboBox.setEnabled(True)
        self.ui.qualityComboBox.setEnabled(True)
        self.ui.subtitlesComboBox.setEnabled(True)
        self.ui.setDownloadFolderButton.setEnabled(True)
        self.ui.embedSubtitlesCheckBox.setEnabled(True)
        self.ui.cropThumbnailsCheckBox.setEnabled(True)
        self.ui.includeIdInFilenameCheckBox.setEnabled(True)
        self.ui.dataPullButton.setEnabled(True)
        self.ui.downloadButton.setEnabled(True)
        self.ui.dataPullButton.setText(
            Config.BUTTON_TEXT[Config.Status.PULLING_DATA][Config.Status.IDLE]
        )
        self.ui.downloadButton.setText(
            Config.BUTTON_TEXT[Config.Status.DOWNLOADING][Config.Status.IDLE]
        )
        self.update_status_indicators(status, percentage=percentage)
    
    
    def start_data_pull(self):
        if not (urls := self.ui.urlEntry.urls()):
            return

        if self.thread_future is None:
            self.ui.urlEntry.setReadOnly(True)
            self.ui.urlEntry.new_urls(urls)
            self.update_status_indicators(Config.Status.PULLING_DATA, (1, len(urls)), 0)
            self.ui.dataPullButton.setText(
                Config.BUTTON_TEXT[Config.Status.PULLING_DATA][Config.Status.RUNNING]
            )
            self.ui.downloadButton.setEnabled(False)
            self.ui.qualityComboBox.setEnabled(False)
            self.ui.subtitlesComboBox.setEnabled(False)
            self.thread_future = self.parent.executor.submit(self.pull_data, urls)
        else:
            self.stop_thread(Config.Status.DATA_PULL_CANCELLED)
            self.ui.dataPullButton.setEnabled(False)
            self.update_status_indicators(Config.Status.CANCELLING_DATA_PULL)


    def start_download(self):
        if not (urls := self.ui.urlEntry.urls()):
            return

        if self.thread_future is None:
            self.ui.urlEntry.setReadOnly(True)
            if self.downloader.cache.available(urls):
                self.update_status_indicators(
                    Config.Status.DOWNLOADING,
                    (1, self.downloader.cache.extracted_url_count),
                    percentage=0
                )
            else:
                self.update_status_indicators(Config.Status.EXTRACTING_URLS, (1, len(urls)), 0)
            self.ui.downloadButton.setText(
                Config.BUTTON_TEXT[Config.Status.DOWNLOADING][Config.Status.RUNNING]
            )
            self.ui.dataPullButton.setEnabled(False)
            self.thread_future = self.parent.executor.submit(self.download, urls)
        else:
            self.stop_thread(Config.Status.DOWNLOAD_CANCELLED)
            self.ui.downloadButton.setEnabled(False)
            self.update_status_indicators(status=Config.Status.CANCELLING_DOWNLOAD)


    def url_extracted_hook(self, status, processed_url_count, total_url_count):
        if self.cancel_progress:
            raise self.ForceCancel
            
        if processed_url_count + 1 <= total_url_count:
            processed_url_count += 1

        try:
            percentage = int(((processed_url_count - 1) / total_url_count) * 100)
        except:
            return

        self.run_in_gui_thread(
            lambda: self.update_status_indicators(
                status,
                (processed_url_count, total_url_count),
                percentage
            )
        )


    def download_progress_hook(self, percentage, processed_url_count, total_url_count):
        if self.cancel_progress:
            raise self.ForceCancel

        if processed_url_count + 1 <= total_url_count:
            self.run_in_gui_thread(
                lambda:
                    self.update_status_indicators(
                        Config.Status.DOWNLOADING,
                        (processed_url_count + 1, total_url_count),
                        percentage
                    )
            )


    def url_downloaded_hook(self, processed_url_count, total_url_count, url):
        if url:
            self.run_in_gui_thread(lambda: self.ui.urlEntry.remove_url(url))

        if self.cancel_progress:
            raise self.ForceCancel

        if processed_url_count < total_url_count:
            percentage = 0
        else:
            percentage = None

        if processed_url_count + 1 <= total_url_count:
            self.run_in_gui_thread(
                lambda:
                    self.update_status_indicators(
                        Config.Status.DOWNLOADING,
                        (processed_url_count + 1, total_url_count),
                        percentage
                    )
            )
    

    def conversion_progress_hook(self, processed_url_count, total_url_count):
        if self.cancel_progress:
            raise self.ForceCancel
        self.run_in_gui_thread(
            lambda:
                self.update_status_indicators(
                    Config.Status.CONVERTING,
                    (processed_url_count + 1, total_url_count),
                    percentage=100
                )
        )


    def pull_data(self, urls):
        try:
            self.downloader.fetch_metadata(urls)
        except self.ForceCancel:
            self.prep_thread_exit(Config.Status.DATA_PULL_CANCELLED)
            return
        except self.downloader.NoInternet:
            self.prep_thread_exit(Config.Status.NO_INTERNET)
            return
        except BaseException as e:
            print(e)
            self.prep_thread_exit(Config.Status.DATA_PULL_FAILED)
            return

        if self.downloader.logs.all_failed():
            self.prep_thread_exit(Config.Status.DATA_PULL_FAILED)
            return

        self.run_in_gui_thread(self.show_new_subtitles)
        self.run_in_gui_thread(self.show_new_qualities)

        self.prep_thread_exit(Config.Status.DATA_PULL_FINISHED, percentage=100)


    def download(self, urls):
        try:
            if not self.downloader.cache.available(urls):
                self.downloader.extract_urls(urls)
                if self.downloader.logs.all_failed():
                    self.prep_thread_exit(Config.Status.DOWNLOAD_FAILED)
                    return
                self.run_in_gui_thread(
                    lambda: self.update_status_indicators(
                        Config.Status.DOWNLOADING, 
                        (1, self.downloader.cache.extracted_url_count),
                        percentage=0
                    )
                )
            
            self.run_in_gui_thread(lambda: self.ui.formatComboBox.setEnabled(False))
            self.run_in_gui_thread(lambda: self.ui.qualityComboBox.setEnabled(False))
            self.run_in_gui_thread(lambda: self.ui.subtitlesComboBox.setEnabled(False))
            self.run_in_gui_thread(lambda: self.ui.setDownloadFolderButton.setEnabled(False))
            self.run_in_gui_thread(lambda: self.ui.embedSubtitlesCheckBox.setEnabled(False))
            self.run_in_gui_thread(lambda: self.ui.cropThumbnailsCheckBox.setEnabled(False))
            self.run_in_gui_thread(lambda: self.ui.includeIdInFilenameCheckBox.setEnabled(False))
            
            if subtitles := self.ui.subtitlesComboBox.currentData():
               subtitles = [subtitles]
            else:
                subtitles = None 

            self.run_in_gui_thread(
                lambda:
                    self.ui.urlEntry.new_urls(
                        self.downloader.cache.extracted_urls.union(self.downloader.cache.failed_urls)
                    )
            )

            self.downloader.download(
                download_dir=self.directory_picker.path,
                media_type=self.ui.formatComboBox.currentData(),
                subtitles=subtitles,
                quality=self.ui.qualityComboBox.currentData(),
                embed_subtitles=self.ui.embedSubtitlesCheckBox.isChecked(),
                crop_thumbnails=self.ui.cropThumbnailsCheckBox.isChecked(),
                include_id_in_filename=self.ui.includeIdInFilenameCheckBox.isChecked()
            )
        except self.ForceCancel:
            self.prep_thread_exit(Config.Status.DOWNLOAD_CANCELLED)
            return
        except self.downloader.NoInternet:
            self.prep_thread_exit(Config.Status.NO_INTERNET)
            return
        except BaseException as e:
            print(e)
            self.prep_thread_exit(Config.Status.DOWNLOAD_FAILED)
            return
        if self.downloader.logs.all_failed():
            self.prep_thread_exit(Config.Status.DOWNLOAD_FAILED)
            return
        if self.downloader.logs.pending_urls or self.downloader.cache.failed_urls:
            self.prep_thread_exit(Config.Status.DOWNLOAD_PARTIALLY_FAILED)

        self.prep_thread_exit(Config.Status.DOWNLOAD_FINISHED, 100)
   

    def on_url_change(self):
        if not self.ui.urlEntry.isReadOnly() and self.thread_future is None:
            if self.downloader.cache.available(self.ui.urlEntry.urls()) and self.downloader.metadata.exists():
                self.show_new_subtitles()
                self.show_new_qualities()
                self.update_status_indicators(Config.Status.DATA_PULL_FINISHED, percentage=100)
            else:
                self.show_new_qualities(defaults=True)
                self.show_new_subtitles(defaults=True)
                self.update_status_indicators()


    def show_combobox_popup(self, combobox):
        if combobox.isEnabled():
            combobox.showPopup()


    def show_new_qualities(self, defaults=False, only_format_change=False):       
        _format = self.ui.formatComboBox.currentData()

        if defaults or (only_format_change and self.preferred_quality_selected):
            qualities = Config.DEFAULT_QUALITIES[_format]
            self.preferred_quality_selected = True
            self.ui.qualityLabel.setText(Config.QUALITY_LABEL_TEXT[Config.Status.PREFERRED_QUALITY_SELECTED])
        else:
            match _format:
                case "audio":
                    qualities = self.downloader.metadata.bitrates
                case "video":
                    qualities = self.downloader.metadata.resolutions
            qualities = {0: "Best"} | qualities
            self.preferred_quality_selected = False
            self.ui.qualityLabel.setText(Config.QUALITY_LABEL_TEXT[Config.Status.EXACT_QUALITY_SELECTED])

        self.ui.qualityComboBox.clear()
        for data, value in qualities.items():
            self.ui.qualityComboBox.addItem(value, data)

        if (
            (quality := self.last_used_quality[self.preferred_quality_selected][_format]) in qualities
            or (quality := self.last_used_quality[not self.preferred_quality_selected][_format]) in qualities
        ):
            self.ui.qualityComboBox.setCurrentIndex(
                self.ui.qualityComboBox.findData(quality)
            )
        elif (quality := self.parent.settings.value(f"{_format.lower()}_quality", type=int)) in qualities:
            self.ui.qualityComboBox.setCurrentIndex(
                self.ui.qualityComboBox.findData(quality)
            )
        else:
            self.ui.qualityComboBox.setCurrentIndex(0)


    def show_new_subtitles(self, defaults=False):
        not_empty = self.downloader.metadata.subtitles and not defaults
        
        if not_empty:
            subtitles = {None: "None"} | self.downloader.metadata.subtitles
        else:
            subtitles = {}

        self.ui.subtitlesComboBox.clear()
        for data, value in subtitles.items():
            self.ui.subtitlesComboBox.addItem(value, data)

        if not_empty:
            if self.last_used_subtitle_lang in subtitles:
                self.ui.subtitlesComboBox.setCurrentIndex(
                    self.ui.subtitlesComboBox.findData(self.last_used_subtitle_lang)
                )
            elif (lang_code := self.parent.settings.value("subtitle_lang", "")) in subtitles:
                self.ui.subtitlesComboBox.setCurrentIndex(
                    self.ui.subtitlesComboBox.findData(lang_code)
                )
            else:
                locale = QLocale.system()
                if (
                    (lang_code := locale.bcp47Name()) in subtitles
                    or (lang_code := QLocale.languageToCode(locale.language())) in subtitles
                ):
                    self.ui.subtitlesComboBox.setCurrentIndex(
                        self.ui.subtitlesComboBox.findData(lang_code)
                    )
                else:
                    self.ui.subtitlesComboBox.setCurrentIndex(0)


    def update_last_used_quality(self):
        self.last_used_quality[
            self.preferred_quality_selected
        ][
            self.ui.formatComboBox.currentData()
        ] = self.ui.qualityComboBox.currentData()


    def update_last_used_subtitle_lang(self):
        self.last_used_subtitle_lang = self.ui.subtitlesComboBox.currentData()


    def stop_thread(self, status=None):
        if self.thread_future is not None:
            if self.thread_future.cancel():
                if status is not None:
                    self.prep_thread_exit(status)
            else:
                self.cancel_progress = True


    def destroy(self):
        self.stop_thread()
        self.deleteLater()


    def run_in_gui_thread(self, fn):
        QTimer.singleShot(0, self, fn)


    class ForceCancel(BaseException): pass