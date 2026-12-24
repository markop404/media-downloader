import socket
from os import path
from re import search


class Downloader:
    MAX_RETRIES = 1

    def __init__(
        self,
        download_progress_hook=None,
        url_downloaded_hook=None,
        url_extracted_hook=None,
        url_fetched_hook=None,
        conversion_progress_hook=None,
        import_lock=None
    ):
        self.logs = self.Logs()
        self.metadata = self.Metadata()
        self.cache = self.Cache()
        self.hooks = self.Hooks(
            download_progress=download_progress_hook,
            url_downloaded=url_downloaded_hook,
            url_extracted=url_extracted_hook,
            url_fetched=url_fetched_hook,
            conversion_progress=conversion_progress_hook
        )
        self.import_lock = import_lock


    def download(
        self,
        urls=None,
        download_dir="",
        media_type="video",
        subtitles=None,
        quality=None,
        embed_subtitles=True,
        crop_thumbnails=False,
        include_id_in_filename=True
    ):
        if self.cache.available(urls) or not urls:
            urls = self.cache.extracted_urls
        YoutubeDL, DownloadError = self.get_yt_dlp()
        self.logs.__init__(urls.copy())
        pending_urls = urls.copy()
        processed_url_count = 0

        params = {
            "quiet": True,
            "noplaylist": True,
            "noprogress": True,
            "outtmpl": {
                "default": path.join(
                    download_dir,
                    f"%(title)s{' [%(id)s]' if include_id_in_filename else ''}.%(ext)s"
                ),
                "pl_thumbnail": "",
            },
            "windowsfilenames": True,
            "postprocessors": [
                {
                    "key": "FFmpegMetadata",
                    "add_chapters": True,
                    "add_infojson": "if_exists",
                    "add_metadata": True,
                },
                {
                    "key": "EmbedThumbnail",
                    "already_have_thumbnail": False,
                },
            ],
            "postprocessor_args": {},
            "writethumbnail": True,
        }
        if callable(self.hooks.download_progress):
            params["progress_hooks"] = [
                lambda data: self.hooks.download_progress(data, processed_url_count, self.logs.total_url_count)
            ]
        if callable(self.hooks.conversion_progress):
            params["postprocessor_hooks"] = [
                lambda _: self.hooks.conversion_progress(processed_url_count, self.logs.total_url_count)
            ]
        if crop_thumbnails:
            params["postprocessor_args"]["thumbnailsconvertor+ffmpeg_o"] = ["-vf", "crop=ih"]
        if subtitles:
            params["writesubtitles"] = True
            params["subtitleslangs"] = subtitles
            if embed_subtitles:
                params["postprocessors"].append(
                    {"key": "FFmpegEmbedSubtitle", "already_have_subtitle": False}
                )
        if media_type == "video":
            params["format"] = "bestvideo*+bestaudio/best"
            params["merge_output_format"] = "mp4"
            if quality:
                params["format_sort"] = [f"res:{quality}"]
        elif media_type == "audio":
            params["format"] = "bestaudio/best"
            params["final_ext"] = "mp3"
            params["postprocessors"] = [
                {
                    "key": "FFmpegExtractAudio",
                    "nopostoverwrites": False,
                    "preferredcodec": "mp3",
                    "preferredquality": "5",
                }
            ] + params["postprocessors"]
            if quality:
                params["format_sort"] = [f"abr:{quality}"]

        youtube_dl = YoutubeDL(params)

        for attempt in range(self.MAX_RETRIES + 1):
            for url in pending_urls:
                try:
                    youtube_dl.download(url)
                except DownloadError as e:
                    print(e)
                    self.check_internet()
                    url = None
                else:
                    processed_url_count += 1
                    self.logs.pending_urls.discard(url)
                if callable(self.hooks.url_downloaded):
                    self.hooks.url_downloaded(processed_url_count, self.logs.total_url_count, url)

            if self.logs.pending_urls and attempt != (self.MAX_RETRIES):
                pending_urls = self.logs.pending_urls.copy()
            else:
               break


    def extract_urls(self, urls):
        if self.cache.available(urls):
            self.logs.__init__()
            return
        
        YoutubeDL, DownloadError = self.get_yt_dlp()
        youtube_dl = YoutubeDL({
            "extract_flat": "in_playlist",
            "quiet": True,
            "noplaylist": True
        })
        self.logs.__init__(urls.copy())
        extracted_urls = set()
        pending_urls = urls.copy()
        processed_url_count = 0

        for attempt in range(self.MAX_RETRIES + 1):
            for url in pending_urls:
                try:
                    url_data = youtube_dl.extract_info(url, download=False)
                except DownloadError as e:
                    print(e)
                    self.check_internet()
                else:
                    if url_entries := self.get_value_if_exists("entries", url_data, list):
                        for entry in url_entries:
                            if url_entry := self.get_value_if_exists("url", entry, str):
                                extracted_urls.add(url_entry)
                    else:
                        extracted_urls.add(url)
                    processed_url_count += 1
                    self.logs.pending_urls.discard(url)
                if callable(self.hooks.url_extracted):
                    self.hooks.url_extracted(processed_url_count, self.logs.total_url_count)

            if self.logs.pending_urls and attempt != (self.MAX_RETRIES):
                pending_urls = self.logs.pending_urls.copy()
            else:
                break
        
        self.cache.__init__(
            urls=urls.copy(),
            extracted_urls=extracted_urls,
            failed_urls=self.logs.pending_urls
        )
        self.metadata.__init__()


    def fetch_metadata(self, urls):
        YoutubeDL, DownloadError = self.get_yt_dlp()
        youtube_dl = YoutubeDL({
            "quiet": True,
            "noplaylist": True,
            "writesubtitles": True,
            "allsubtitles": True,
            "extract_flat": "in_playlist"
        })
        self.logs.__init__(urls.copy())
        pending_urls = urls.copy()
        extracted_urls = set()
        processed_url_count = 0
        all_bitrates = set()
        all_resolutions = set()
        all_subtitles = {}

        for attempt in range(self.MAX_RETRIES + 1):
            for url in pending_urls:
                try:
                    url_data = youtube_dl.extract_info(url, download=False)
                except DownloadError as e:
                    print(e)
                    self.check_internet()
                else:
                    if url_entries := self.get_value_if_exists("entries", url_data, list):
                        for entry in url_entries:
                            if url_entry := self.get_value_if_exists("url", entry, str):
                                self.logs.pending_urls.add(url_entry)
                                extracted_urls.add(url_entry)
                                self.logs.total_url_count += 1
                    else:
                        extracted_urls.add(url)
                        if formats := self.get_value_if_exists("formats", url_data, list):
                            bitrates = set()
                            resolutions = set()
                            
                            for _format in formats:
                                if (
                                    (format_note := self.get_value_if_exists("format_note", _format, str)) and
                                    (resolution_search := search(r"([0-9]+)p", format_note))
                                ):
                                    resolutions.add(int(resolution_search.group(1)))
                                if format_abr := self.get_value_if_exists("abr", _format, float):
                                    bitrates.add(int(format_abr))

                            if bitrates and not all_bitrates:
                                all_bitrates = bitrates
                            else:
                                all_bitrates.intersection_update(bitrates)
                            if resolutions and not all_resolutions:
                                all_resolutions = resolutions
                            else:
                                all_resolutions.intersection_update(resolutions)

                        if subtitles := self.get_value_if_exists("subtitles", url_data, dict):
                            for subtitle_lang, subtitle_details in subtitles.items():
                                for subtitle_detail in subtitle_details:
                                    if subtitle_name := self.get_value_if_exists("name", subtitle_detail, str):
                                        all_subtitles[subtitle_lang] = subtitle_name
                                        break

                    self.logs.pending_urls.discard(url)
                    processed_url_count += 1

                if callable(self.hooks.url_fetched):
                    self.hooks.url_fetched(processed_url_count, self.logs.total_url_count)

            if self.logs.pending_urls and attempt != (self.MAX_RETRIES):
                pending_urls = self.logs.pending_urls.copy()
            else:
                break

        self.cache.__init__(
            urls= urls.copy(),
            extracted_urls=extracted_urls,
            failed_urls=self.logs.pending_urls
        )

        resolutions = {}
        for resolution in sorted(all_resolutions, reverse=True):
            resolutions[resolution] = f"{resolution}p"
        bitrates = {}
        for bitrate in sorted(all_bitrates, reverse=True):
            bitrates[bitrate] = f"{bitrate} kbps"
        subtitles = dict(sorted(all_subtitles.items(), key=lambda i: i[1]))
        self.metadata.__init__(resolutions=resolutions, bitrates=bitrates, subtitles=subtitles)


    class Logs:
        def __init__(self, pending_urls=set()):
            self.pending_urls = pending_urls
            self.total_url_count = len(pending_urls)

        def all_failed(self):
            return len(self.pending_urls) == self.total_url_count


    class Metadata:
        def __init__(self, resolutions={}, bitrates={}, subtitles={}):
            self.resolutions = resolutions
            self.bitrates = bitrates
            self.subtitles = subtitles

        def exists(self):
            return self.resolutions or self.bitrates


    class Cache:
        def __init__(self, urls=set(), extracted_urls=set(), failed_urls=set()):
            self.urls = urls
            self.extracted_urls = extracted_urls
            self.extracted_url_count = len(extracted_urls)
            self.failed_urls = failed_urls

        def available(self, urls):
            return urls and (urls == self.urls or urls == self.extracted_urls)


    class Hooks:
        def __init__(
            self,
            download_progress=None,
            url_downloaded=None,
            url_extracted=None,
            url_fetched=None,
            conversion_progress=None
        ):
            self._download_progress = download_progress,
            self.url_downloaded = url_downloaded,
            self.url_extracted = url_extracted,
            self.url_fetched = url_fetched,
            self.conversion_progress = conversion_progress

        def download_progress(self, progress_data, processed_url_count, total_url_count):
            if percentage := self.get_value_if_exists("_percent", progress_data, float):
                percentage = int(percentage)
            else:
                percentage = None
            
            self._download_progress(percentage, processed_url_count, total_url_count)


    def check_internet(self):
        socket.setdefaulttimeout(2)
        try:
            socket.gethostbyname("www.cloudflare.com")
        except (socket.error, socket.timeout):
            raise self.NoInternet


    def get_yt_dlp(self):
        if self.import_lock is not None:
            self.import_lock.acquire()

        from yt_dlp import YoutubeDL
        from yt_dlp.utils import DownloadError
        
        if self.import_lock is not None:
            self.import_lock.release()

        return YoutubeDL, DownloadError


    @staticmethod
    def get_value_if_exists(key, _dict, _type=None):
        if key in _dict:
            value = _dict[key]
            if _type is None:
                return value
            elif isinstance(value, _type):
                return value


    class NoInternet(BaseException): pass