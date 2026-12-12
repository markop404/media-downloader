from time import sleep

from PySide6.QtWidgets import QWidget, QApplication
from PySide6.QtCore import QCoreApplication, QSize, QLocale
from PySide6.QtGui import QPixmap, QKeySequence, QShortcut

from .config import Config
from .directory_picker import DirectoryPicker
from ..ui import Ui_Tab
from .. import utils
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
        self.event_invoker = utils.Invoker()
        self.connect_signals_and_slots()
        self.downloader = Downloader(
            download_progress_func=self.download_progress,
            url_downloaded_func=self.url_download_progress,
            url_extracted_func=lambda
                processed_url_count,
                total_url_count,
                situation="extracting_urls":
                    self.url_extraction_progress(situation, processed_url_count, total_url_count),
            url_fetched_func=lambda
                processed_url_count,
                total_url_count,
                situation="pulling_data":
                    self.url_extraction_progress(situation, processed_url_count, total_url_count),
            conversion_progress_func=self.postprocess_progress,
            import_lock=QApplication.instance().updater.LOCK
        )


    def setup_ui(self, _format):
        self.ui = Ui_Tab()
        self.ui.setupUi(self)

        QShortcut(QKeySequence("Alt+f"), self).activated.connect(lambda: self.show_combobox_popup(self.ui.formatComboBox))
        QShortcut(QKeySequence("Alt+q"), self).activated.connect(lambda: self.show_combobox_popup(self.ui.qualityComboBox))
        QShortcut(QKeySequence("Alt+s"), self).activated.connect(lambda: self.show_combobox_popup(self.ui.subtitlesComboBox))
        
        self.ui.qualityComboBox.clear()
        for data, value in Config.DEFAULT_QUALITIES[_format].items():
            self.ui.qualityComboBox.addItem(value, data)


    def setup_vars(self, parent):
        self.parent = parent
        self.thread_future = None
        self.cancel_progress = False
        self.thread_running = False
        self.being_destroyed = False
        self.changing_plain_text_edit = False
        self.changing_combobox = False
        self.preferred_quality_selected = True
        self.last_used_subtitle_lang = ""
        self.last_used_quality = {
            True: {"Audio": None, "Video": None},
            False: {"Audio": None, "Video": None}
        }
    

    def connect_signals_and_slots(self):
        self.ui.dataPullButton.clicked.connect(self.start_update_info)
        self.ui.downloadButton.clicked.connect(self.start_download)
        self.ui.setDownloadFolderButton.clicked.connect(self.directory_picker.open)
        self.ui.formatComboBox.currentTextChanged.connect(lambda: self.show_new_qualities(only_format_change=True))
        self.ui.urlEntry.textChanged.connect(self.on_url_change)
        self.ui.qualityComboBox.currentTextChanged.connect(self.update_last_used_quality)
        self.ui.subtitlesComboBox.currentTextChanged.connect(self.update_last_used_subtitle_lang)


    def update_status_indicators(self, situation=None, progress=None, percentage=None):
        tab_index = self.parent.ui.tabWidget.indexOf(self)
        if situation:
            if progress and len(progress) == 2:
                progress_text = f" {progress[0]}/{progress[1]}"
            else:
                progress_text = ""

            self.ui.statusLabel.setText(f"{Config.STATUS_LABEL_TEXT[situation]}{progress_text}")
            if percentage is not None:
                self.ui.progressBar.setValue(percentage)
            self.parent.update_tab(tab_index, situation, progress)
            self.ui.statusIconLabel.setPixmap(Config.STATUS_LABEL_ICONS[situation].pixmap(QSize(28, 28)))
        else:
            self.ui.statusLabel.setText(str())
            self.ui.progressBar.setValue(0)
            self.parent.update_tab(tab_index)
            self.ui.statusIconLabel.setPixmap(QPixmap())


    def update_download_directory_indicators(self, path, anchor):
        self.ui.downloadFolderIndicatorLabel.setText(anchor)
        self.ui.downloadFolderIndicatorLabel.setToolTip(path)


    def prep_thread_start(self):
        self.thread_running = True
        urls = utils.plain_text_to_set(self.ui.urlEntry.toPlainText())
        self.ui.urlEntry.setReadOnly(True)

        return urls
    

    def prep_thread_exit(self, situation=None, percentage=0):
        if not self.being_destroyed:
            self.thread_running = False
            self.cancel_progress = False
            self.run_in_gui_thread(lambda: self.restore_widgets_to_normal(situation, percentage))
    

    def restore_widgets_to_normal(self, situation, percentage):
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
        self.ui.dataPullButton.setText(Config.BUTTON_TEXT["refresh"]["default"])
        self.ui.downloadButton.setText(Config.BUTTON_TEXT["download"]["default"])
        self.update_status_indicators(situation, percentage=percentage)
    
    
    def start_update_info(self):
        if not self.ui.urlEntry.toPlainText():
            return

        if self.thread_alive():
            self.cancel_thread("data_pull_cancelled")
            self.ui.dataPullButton.setEnabled(False)
            self.update_status_indicators("cancelling_data_pull")
        else:
            urls = self.prep_thread_start()
            self.change_plain_text_edit(utils.list_to_plain_text(urls))
            self.update_status_indicators("pulling_data", (1, len(urls)), 0)
            self.ui.dataPullButton.setText(Config.BUTTON_TEXT["refresh"]["secondary"])
            self.ui.downloadButton.setEnabled(False)
            self.ui.qualityComboBox.setEnabled(False)
            self.ui.subtitlesComboBox.setEnabled(False)
            self.thread_future = self.parent.executor.submit(self.update_info, urls)


    def start_download(self):
        if not self.ui.urlEntry.toPlainText():
            return

        if self.thread_alive():
            self.cancel_thread("download_cancelled")
            self.ui.downloadButton.setEnabled(False)
            self.update_status_indicators(situation="cancelling_download")
        else:
            urls = self.prep_thread_start()
            if self.downloader.cache.available(urls):
                self.update_status_indicators("downloading", (1, self.downloader.cache.extracted_url_count), 0)
            else:
                self.update_status_indicators("extracting_urls", (1, len(urls)), 0)
            self.ui.downloadButton.setText(Config.BUTTON_TEXT["download"]["secondary"])
            self.ui.dataPullButton.setEnabled(False)
            self.thread_future = self.parent.executor.submit(self.download, urls)


    def url_extraction_progress(self, situation, processed_url_count, total_url_count):
        if self.cancel_progress:
            raise self.ForceCancel
        if processed_url_count + 1 <= total_url_count:
            processed_url_count += 1

        try:
            percentage = int(((processed_url_count - 1) / total_url_count) * 100)
        except:
            return

        self.run_in_gui_thread(lambda: self.update_status_indicators(situation, (processed_url_count, total_url_count), percentage))


    def download_progress(self, percentage, processed_url_count, total_url_count):
        if self.cancel_progress:
            raise self.ForceCancel
        if processed_url_count + 1 <= total_url_count:
            self.run_in_gui_thread(lambda: self.update_status_indicators("downloading", (processed_url_count + 1, total_url_count), percentage))


    def url_download_progress(self, processed_url_count, total_url_count, url):
        if url: self.remove_urls_from_entry([url])
        if self.cancel_progress:
            raise self.ForceCancel

        if processed_url_count < total_url_count:
            percentage = 0
        else:
            percentage = None
        if processed_url_count + 1 <= total_url_count:
            self.run_in_gui_thread(lambda: self.update_status_indicators("downloading", (processed_url_count + 1, total_url_count), percentage))
    

    def postprocess_progress(self, processed_url_count, total_url_count):
        if self.cancel_progress:
            raise self.ForceCancel
        self.run_in_gui_thread(lambda: self.update_status_indicators("converting", (processed_url_count + 1, total_url_count), 100))


    def update_info(self, urls):
        try:
            self.downloader.fetch_metadata(urls)
        except self.ForceCancel:
            self.prep_thread_exit("data_pull_cancelled")
            return
        except self.downloader.NoInternet:
            self.prep_thread_exit("no_internet")
            return
        except BaseException as e:
            print(e)
            self.prep_thread_exit("data_pull_failed")
            return

        if self.downloader.logs.all_failed():
            self.prep_thread_exit("data_pull_failed")
            return

        self.run_in_gui_thread(self.show_new_subtitles)
        self.run_in_gui_thread(self.show_new_qualities)

        self.prep_thread_exit("data_pull_finished", percentage=100)


    def download(self, urls):
        try:
            if not self.downloader.cache.available(urls):
                self.downloader.extract_urls(urls)
                if self.downloader.logs.all_failed():
                    self.prep_thread_exit("download_failed")
                    return
                self.run_in_gui_thread(lambda: self.update_status_indicators("downloading", (1, self.downloader.cache.extracted_url_count), 0))
            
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
                    self.change_plain_text_edit(
                        utils.list_to_plain_text(
                            self.downloader.cache.extracted_urls.union(self.downloader.cache.failed_urls)
                        )
                    )
            )

            self.downloader.download(
                download_dir=self.directory_picker.path,
                file_type=Config.FORMATS[self.ui.formatComboBox.currentText()],
                subtitles=subtitles,
                quality=self.ui.qualityComboBox.currentData(),
                embed_subtitles=self.ui.embedSubtitlesCheckBox.isChecked(),
                crop_thumbnails=self.ui.cropThumbnailsCheckBox.isChecked(),
                include_id_in_filename=self.ui.includeIdInFilenameCheckBox.isChecked()
            )
        except self.ForceCancel:
            self.prep_thread_exit("download_cancelled")
            return
        except self.downloader.NoInternet:
            self.prep_thread_exit("no_internet")
            return
        except BaseException as e:
            print(e)
            self.prep_thread_exit("download_failed")
            return
        if self.downloader.logs.all_failed():
            self.prep_thread_exit("download_failed")
            return
        if self.downloader.logs.pending_urls or self.downloader.cache.failed_urls:
            self.prep_thread_exit("download_partially_failed")

        self.prep_thread_exit("download_finished", 100)


    def remove_urls_from_entry(self, urls):
        text = self.ui.urlEntry.toPlainText()
        self.run_in_gui_thread(lambda: self.change_plain_text_edit(utils.remove_lines(text, urls)))
   

    def on_url_change(self):
        if not self.changing_plain_text_edit and not self.thread_running:
            if self.downloader.cache.available(
                utils.plain_text_to_set(self.ui.urlEntry.toPlainText())
            ) and self.downloader.metadata.exists():
                self.show_new_subtitles()
                self.show_new_qualities()
                self.update_status_indicators("data_pull_finished", percentage=100)
            else:
                self.show_new_qualities(defaults=True)
                self.show_new_subtitles(defaults=True)
                self.update_status_indicators()


    def show_combobox_popup(self, combobox):
        if not self.thread_running:
            combobox.showPopup()


    def run_in_gui_thread(self, fn):
        QCoreApplication.postEvent(
            self.event_invoker,
            utils.InvokeEvent(fn)
        )


    def show_new_qualities(self, defaults=False, only_format_change=False):       
        _format = self.ui.formatComboBox.currentText()

        if defaults or (only_format_change and self.preferred_quality_selected):
            qualities = Config.DEFAULT_QUALITIES[self.ui.formatComboBox.currentText()]
            self.preferred_quality_selected = True
            self.ui.qualityLabel.setText(Config.QUALITY_LABEL_TEXT["preferred"])
        else:
            match Config.FORMATS[_format]:
                case "mp3":
                    qualities = self.downloader.metadata.bitrates
                case "mp4":
                    qualities = self.downloader.metadata.resolutions
            qualities = {0: "Best"} | qualities
            self.preferred_quality_selected = False
            self.ui.qualityLabel.setText(Config.QUALITY_LABEL_TEXT["exact"])
        
        self.changing_combobox = True
        self.ui.qualityComboBox.clear()
        for data, value in qualities.items():
            self.ui.qualityComboBox.addItem(value, data)
        self.changing_combobox = False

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

        self.changing_combobox = True
        self.ui.subtitlesComboBox.clear()
        for data, value in subtitles.items():
            self.ui.subtitlesComboBox.addItem(value, data)
        self.changing_combobox = False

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
        if not self.changing_combobox:
            self.last_used_quality[self.preferred_quality_selected][self.ui.formatComboBox.currentText()] = self.ui.qualityComboBox.currentData()


    def update_last_used_subtitle_lang(self):
        if not self.changing_combobox:
            self.last_used_subtitle_lang = self.ui.subtitlesComboBox.currentData()


    def change_plain_text_edit(self, text=""):
        self.changing_plain_text_edit = True
        self.ui.urlEntry.setPlainText(text)
        self.changing_plain_text_edit = False


    def cancel_thread(self, situation=None):
        if self.thread_future:
            if self.thread_future.cancel() and situation:
                self.prep_thread_exit(situation)
            else:
                self.cancel_progress = True


    def thread_alive(self):
        return self.thread_running or (self.thread_future and self.thread_future.running())


    def destroy(self):
        self.being_destroyed = True
        self.cancel_thread()
        self.deleteLater()


    class ForceCancel(BaseException): pass