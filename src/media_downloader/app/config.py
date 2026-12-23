from PySide6.QtGui import QIcon


class Config:
    APP_NAME = "Media Downloader"
    STATUS_LABEL_TEXT = {
        "download_failed": "All downloads failed",
        "download_partially_failed": "Some downloads failed",
        "download_cancelled": "Download cancelled",
        "download_finished": "Download complete",
        "cancelling_download": "Cancelling download…",
        "downloading": "Downloading…",
        "extracting_urls": "Analyzing URLs…",
        "data_pull_failed": "Failed to load options",
        "data_pull_cancelled": "Loading options cancelled",
        "data_pull_finished": "Options loaded",
        "cancelling_data_pull": "Cancelling options loading…",
        "pulling_data": "Loading options…",
        "converting": "Converting…",
        "no_internet": "No internet connection",
    }
    STATUS_LABEL_ICONS = {
        "download_failed": QIcon(QIcon.fromTheme(QIcon.ThemeIcon.DialogWarning)),
        "download_partially_failed": QIcon(QIcon.fromTheme(QIcon.ThemeIcon.MediaPlaybackStart)),
        "download_cancelled": QIcon(QIcon.fromTheme(QIcon.ThemeIcon.DialogWarning)),
        "download_finished": QIcon(QIcon.fromTheme(QIcon.ThemeIcon.MediaPlaybackStart)),
        "cancelling_download": QIcon(QIcon.fromTheme(QIcon.ThemeIcon.DialogWarning)),
        "downloading": QIcon(QIcon.fromTheme(QIcon.ThemeIcon.GoDown)),
        "extracting_urls": QIcon(QIcon.fromTheme(QIcon.ThemeIcon.ViewRefresh)),
        "data_pull_failed": QIcon(QIcon.fromTheme(QIcon.ThemeIcon.DialogWarning)),
        "data_pull_cancelled": QIcon(QIcon.fromTheme(QIcon.ThemeIcon.DialogWarning)),
        "data_pull_finished": QIcon(QIcon.fromTheme(QIcon.ThemeIcon.DialogInformation)),
        "cancelling_data_pull": QIcon(QIcon.fromTheme(QIcon.ThemeIcon.DialogWarning)),
        "pulling_data": QIcon(QIcon.fromTheme(QIcon.ThemeIcon.ViewRefresh)),
        "converting": QIcon(QIcon.fromTheme(QIcon.ThemeIcon.GoDown)),
        "no_internet": QIcon(QIcon.fromTheme(QIcon.ThemeIcon.NetworkOffline)),
    }
    TAB_TEXT = {
        "download_failed": "Failed",
        "download_partially_failed": "Finished",
        "download_cancelled": "Cancelled",
        "download_finished": "Finished",
        "cancelling_download": "Cancelling…",
        "downloading": "Downloading…",
        "extracting_urls": "Analyzing…",
        "data_pull_failed": "Failed",
        "data_pull_cancelled": "Cancelled",
        "data_pull_finished": "Finished",
        "cancelling_data_pull": "Cancelling…",
        "pulling_data": "Loading options…",
        "converting": "Downloading…",
        "no_internet": "Failed",
    }
    BUTTON_TEXT = {
        "download": {
            "default": "&Download",
            "secondary": "Cancel &Download",
        },
        "refresh": {
            "default": "&Load Options",
            "secondary": "Cancel Option &Loading",
        },
    }
    QUALITY_LABEL_TEXT = {
        "preferred": "Preferred <u>Q</u>uality:",
        "exact": "<u>Q</u>uality:",
    }
    FORMATS = {
        "Audio": "mp3",
        "Video": "mp4",
    }
    DEFAULT_QUALITIES = {
        "Audio": {
            0: "Best",
            256: "256kbps",
            192: "192kbps",
            160: "160kbps",
            128: "128kbps",
            96: "96kbps",
            64: "64kbps",
            48: "48kbps",
        },
        "Video": {
            0: "Best",
            2160: "2160p",
            1440: "1440p",
            1080: "1080p",
            720: "720p",
            480: "480p",
            360: "360p",
            240: "240p",
            144: "144p",
        },
    }
    EMPTY_TAB_TEXT = "New Tab"