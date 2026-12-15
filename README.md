<h1>
<p align="center">
  <img width="100" src="/resources/icon.png" alt="Logo">
  <br>Media Downloader
</h1>
  <p align="center">
    <strong>Download video/audio from the web</strong>
    <br>
    <a href="https://downloader.markopejic.com/">Website</a>
    &nbsp;·&nbsp;
    <a href="#installation">Installation</a>
    &nbsp;·&nbsp;
    <a href="#about">About</a>
    &nbsp;·&nbsp;
    <a href="#support">Support</a>
  </p>
  <p align="center">
    <img src="/resources/screenshots/plasma-light.png" width="600" alt="Screenshot">
  </p>
</p>

## About

A simple Qt frontend for [yt-dlp](https://github.com/yt-dlp/yt-dlp) written in Python.

- Supports [hundreds of websites](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md)
- Supports downloading mp3 and mp4
- Supports downloading & embedding subtitles
- Allows you to download and work with multiple URLs at once
- Automatically embeds video chapters, thumbnails & metadata
- Supports cropping thumbnails/album art to square shape (useful when downloading music)

## Installation

### Linux

<p>
  <a href="https://flathub.org/apps/com.markopejic.downloader">
    <img src="/resources/readme/flathub-badge.svg" width="150">
  </a>
</p>

```bash
flatpak install flathub com.markopejic.downloader
```

<p>
  <a href="https://snapcraft.io/marko-pejic-media-downloader">
    <img src="/resources/readme/snap-store-badge.svg" width="170">
  </a>
</p>

```bash
snap install marko-pejic-media-downloader
```

### Windows

Media Downloader has been taken off the Microsoft Store on 2026-12-15 because Microsoft received a "Content Infringement Complaint". I am working on resolving the issue, however Media Downloader might end up ceasing to exist on Windows because I'm neither rich enough nor do I have the time to deal with the legal system.

### macOS

No binaries are currently built for macOS, see [instructions for running from source](#running-from-source-on-macos).

## Support

The easiest way to support this project is to star it on GitHub and recommend the app to others.

You can also make a [donation](https://downloader.markopejic.com/donate).

## Goals

This project aims to create an application that:

- automates things that would have to be done manually on other similar frontends,
- only has the most used features,
- has a powerful yet simple and streamlined user interface and
- is lightweight and has a small amount of dependencies.

It does not aim to create an app that supports:

- translations (that would require substantial changes to the code for few benefits) or
- advanced configuration options.

It will probably never support macOS because:

- I don't want to pay a subscription to be an ["Apple Developer"](https://developer.apple.com/programs/),
- I don't have any Mac hardware lying around,
- that would require substantial changes, like redesigning the app icon, supporting the menu bar, dock...
- the app wouldn't get accepted in the App Store in the first place as it doesn't meet their [guidelines](https://developer.apple.com/app-store/review/guidelines/#5.2.3) and
- I don't want to have an automatic update system just for macOS.

## Contributing

Contributions are highly appreciated as long as they follow the project's [goals](#goals).

## License

All versions above (including) 3.1.0 are licensed under [GPL version 3 or later](https://www.gnu.org/licenses/gpl-3.0.html). All versions below 3.1.0 are closed source and are not available in this repository.

## Disclaimer

Videos on YouTube and other sites may be subject to DMCA protection. The authors of Media Downloader do not endorse, and are not responsible for, the use of this application in means that will violate these laws.

## Running from source on macOS

> [!IMPORTANT]
> The instructions below assume you have [Homebrew](https://brew.sh/) installed.

1. Install Python:

```bash
brew install python3
```

2. Install FFmpeg:

```bash
brew install ffmpeg
```

3. Clone this repo:

```bash
git clone https://github.com/markop404/media-downloader/ && cd media-downloader
```

4. Create & enter a Python virtual environment:

```bash
python3 -m venv .venv && source .venv/bin/activate
```

4. Install the app:

```bash
pip install .
```

5. Run the app:

```bash
media-downloader
```

To update the app in the future:

```bash
git pull && pip install --upgrade .
```
