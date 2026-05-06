# YouTube to MP3 Downloader

A professional Desktop Application built with Python, Tkinter, and `yt-dlp` for downloading YouTube videos as high-quality MP3 files.

## Prerequisites

1. **Python 3.x**: Ensure Python 3 is installed.
2. **FFmpeg**: `yt-dlp` requires FFmpeg to convert downloaded video/audio into MP3 format.
   - **Windows**: 
     - Download FFmpeg from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) (e.g., `ffmpeg-release-essentials.zip`).
     - Extract it and add the `bin` folder to your system's Environment Variables `PATH`.
     - Alternatively, you can place `ffmpeg.exe` and `ffprobe.exe` directly into this project's root folder.

## Installation

1. Navigate to the project directory:
   ```bash
   cd YT-MP3-Downloader
   ```
2. Install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the application using:
```bash
python main.py
```

1. Paste a valid YouTube URL in the text entry.
2. Choose your preferred download directory using the "Browse" button.
3. Click "Download" and wait for the conversion to finish. The app handles it in the background without freezing the UI!

## Features

- **Modern UI**: Clean and intuitive interface with custom padding and colors.
- **Non-blocking**: Uses multithreading to ensure the UI remains responsive during download.
- **High Quality**: Configured to fetch the best available audio and convert it to 192kbps MP3.
