from PySide6.QtWidgets import QPlainTextEdit


class UrlEntry(QPlainTextEdit):
    def __init__(self, parent):
        super().__init__(parent)

    
    def urls(self):
        urls = set()

        for line in self.toPlainText().splitlines():
            if line := line.strip():
                urls.add(line)
    
        return urls


    def remove_url(self, url):
        text = self.toPlainText()

        if url + "\n" in text:
            text.replace(url + "\n", "")
        elif url in text:
            text.replace(url, "")
        else:
            return

        self.setPlainText(text)


    def new_urls(self, urls):
        self.setPlainText("\n".join(urls))