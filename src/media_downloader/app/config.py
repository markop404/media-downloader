from enum import Enum, auto

from PySide6.QtGui import QIcon


class Config:
    class Status(Enum):
        DOWNLOAD_FAILED = auto()
        DOWNLOAD_PARTIALLY_FAILED = auto()
        DOWNLOAD_CANCELLED = auto()
        DOWNLOAD_FINISHED = auto()
        CANCELLING_DOWNLOAD = auto()
        DOWNLOADING = auto()
        EXTRACTING_URLS = auto()
        DATA_PULL_FAILED = auto()
        DATA_PULL_CANCELLED = auto()
        DATA_PULL_FINISHED = auto()
        CANCELLING_DATA_PULL = auto()
        PULLING_DATA = auto()
        CONVERTING = auto()
        NO_INTERNET = auto()
        IDLE = auto()
        RUNNING = auto()
        PREFERRED_QUALITY_SELECTED = auto()
        EXACT_QUALITY_SELECTED = auto()

    APP_DISPLAY_NAME = "Media Downloader"
    APP_NAME = "MediaDownloader"
    APP_ID = "com.markopejic.downloader"
    APP_AUTHOR = "MarkoPejic"
    APP_AUTHOR_DOMAIN = "markopejic.com"
    STATUS_LABEL_TEXT = {
        Status.DOWNLOAD_FAILED: "All downloads failed",
        Status.DOWNLOAD_PARTIALLY_FAILED: "Some downloads failed",
        Status.DOWNLOAD_CANCELLED: "Download cancelled",
        Status.DOWNLOAD_FINISHED: "Download complete",
        Status.CANCELLING_DOWNLOAD: "Cancelling download…",
        Status.DOWNLOADING: "Downloading…",
        Status.EXTRACTING_URLS: "Analyzing URLs…",
        Status.DATA_PULL_FAILED: "Failed to load options",
        Status.DATA_PULL_CANCELLED: "Loading options cancelled",
        Status.DATA_PULL_FINISHED: "Options loaded",
        Status.CANCELLING_DATA_PULL: "Cancelling options loading…",
        Status.PULLING_DATA: "Loading options…",
        Status.CONVERTING: "Converting…",
        Status.NO_INTERNET: "No internet connection"
    }
    STATUS_LABEL_ICONS = {
        Status.DOWNLOAD_FAILED: QIcon.fromTheme(QIcon.ThemeIcon.DialogWarning),
        Status.DOWNLOAD_PARTIALLY_FAILED: QIcon.fromTheme(QIcon.ThemeIcon.MediaPlaybackStart),
        Status.DOWNLOAD_CANCELLED: QIcon.fromTheme(QIcon.ThemeIcon.DialogWarning),
        Status.DOWNLOAD_FINISHED: QIcon.fromTheme(QIcon.ThemeIcon.MediaPlaybackStart),
        Status.CANCELLING_DOWNLOAD: QIcon.fromTheme(QIcon.ThemeIcon.DialogWarning),
        Status.DOWNLOADING: QIcon.fromTheme(QIcon.ThemeIcon.GoDown),
        Status.EXTRACTING_URLS: QIcon.fromTheme(QIcon.ThemeIcon.ViewRefresh),
        Status.DATA_PULL_FAILED: QIcon.fromTheme(QIcon.ThemeIcon.DialogWarning),
        Status.DATA_PULL_CANCELLED: QIcon.fromTheme(QIcon.ThemeIcon.DialogWarning),
        Status.DATA_PULL_FINISHED: QIcon.fromTheme(QIcon.ThemeIcon.DialogInformation),
        Status.CANCELLING_DATA_PULL: QIcon.fromTheme(QIcon.ThemeIcon.DialogWarning),
        Status.PULLING_DATA: QIcon.fromTheme(QIcon.ThemeIcon.ViewRefresh),
        Status.CONVERTING: QIcon.fromTheme(QIcon.ThemeIcon.GoDown),
        Status.NO_INTERNET: QIcon.fromTheme(QIcon.ThemeIcon.NetworkOffline)
    }
    TAB_TITLES = {
        Status.DOWNLOAD_FAILED: "Failed",
        Status.DOWNLOAD_PARTIALLY_FAILED: "Finished",
        Status.DOWNLOAD_CANCELLED: "Cancelled",
        Status.DOWNLOAD_FINISHED: "Finished",
        Status.CANCELLING_DOWNLOAD: "Cancelling…",
        Status.DOWNLOADING: "Downloading…",
        Status.EXTRACTING_URLS: "Analyzing…",
        Status.DATA_PULL_FAILED: "Failed",
        Status.DATA_PULL_CANCELLED: "Cancelled",
        Status.DATA_PULL_FINISHED: "Finished",
        Status.CANCELLING_DATA_PULL: "Cancelling…",
        Status.PULLING_DATA: "Loading options…",
        Status.CONVERTING: "Downloading…",
        Status.NO_INTERNET: "Failed"
    }
    BUTTON_TEXT = {
        Status.DOWNLOADING: {
            Status.IDLE: "&Download",
            Status.RUNNING: "Cancel &Download"
        },
        Status.PULLING_DATA: {
            Status.IDLE: "&Load Options",
            Status.RUNNING: "Cancel Option &Loading"
        },
    }
    QUALITY_LABEL_TEXT = {
        Status.PREFERRED_QUALITY_SELECTED: "Preferred <u>Q</u>uality:",
        Status.EXACT_QUALITY_SELECTED: "<u>Q</u>uality:"
    }
    FORMATS = {
        "audio": "Audio",
        "video": "Video"
    }
    DEFAULT_QUALITIES = {
        "audio": {
            0: "Best",
            256: "256kbps",
            192: "192kbps",
            160: "160kbps",
            128: "128kbps",
            96: "96kbps",
            64: "64kbps",
            48: "48kbps"
        },
        "video": {
            0: "Best",
            2160: "2160p",
            1440: "1440p",
            1080: "1080p",
            720: "720p",
            480: "480p",
            360: "360p",
            240: "240p",
            144: "144p"
        },
    }
    EMPTY_TAB_TITLE = "New Tab"