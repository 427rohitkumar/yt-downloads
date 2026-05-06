import yt_dlp
import os
import threading
from yt_dlp.utils import DownloadCancelled

class QuietLogger:
    def debug(self, msg): pass
    def warning(self, msg): pass
    def error(self, msg): pass

class YtDownloader:
    @staticmethod
    def get_video_info(url):
        ydl_opts = {
            'quiet': True,
            'extract_flat': False,
            'skip_download': True,
            'no_warnings': True,
            'extractor_args': {'youtube': {'client': ['android', 'web']}},
            'logger': QuietLogger(),
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36',
            'nocheckcertificate': True
            # 'cookiesfrombrowser': ('chrome',)  # Optional: Uncomment for private Instagram reels
        }
        if os.path.exists('cookies.txt'):
            ydl_opts['cookiefile'] = 'cookies.txt'
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                formats = info.get('formats', [])
                heights = set()
                for f in formats:
                    h = f.get('height')
                    if h and isinstance(h, int):
                        heights.add(h)
                resolutions = sorted(list(heights))
                res_strings = [f"{r}p" for r in resolutions]
                if not res_strings:
                    res_strings = ['360p', '480p', '720p', '1080p']
                res_strings.append("Best Available")

                return {
                    'title': info.get('title', 'Unknown Title'),
                    'thumbnail': info.get('thumbnail', None),
                    'resolutions': res_strings
                }
        except Exception as e:
            # Fallback for bot protection: try flat extraction just for thumbnail/title
            ydl_opts['extract_flat'] = True
            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl_fallback:
                    info_fallback = ydl_fallback.extract_info(url, download=False)
                    return {
                        'title': info_fallback.get('title', 'Unknown Title'),
                        'thumbnail': info_fallback.get('thumbnail', None),
                        'resolutions': ['360p', '480p', '720p', '1080p', 'Best Available']
                    }
            except Exception:
                # Second fallback: Bulletproof oEmbed API for title and thumbnail
                try:
                    import requests
                    import re
                    match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11})", url)
                    video_id = match.group(1) if match else None
                    
                    title = "Unknown Title"
                    if video_id:
                        oembed_url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json"
                        res = requests.get(oembed_url, timeout=5)
                        if res.status_code == 200:
                            title = res.json().get('title', "Unknown Title")
                            
                    thumbnail_url = f"https://img.youtube.com/vi/{video_id}/mqdefault.jpg" if video_id else None
                    
                    if not video_id:
                        return None
                        
                    return {
                        'title': title,
                        'thumbnail': thumbnail_url,
                        'resolutions': ['360p', '480p', '720p', '1080p', 'Best Available']
                    }
                except Exception:
                    return None

    def __init__(self, download_dir, progress_callback=None, finished_callback=None, error_callback=None):
        self.download_dir = download_dir
        self.progress_callback = progress_callback
        self.finished_callback = finished_callback
        self.error_callback = error_callback
        self.is_downloading = False
        self.is_cancelled = False

    def cancel(self):
        if self.is_downloading:
            self.is_cancelled = True

    def progress_hook(self, d):
        if getattr(self, 'is_cancelled', False):
            raise DownloadCancelled("Download cancelled by user")
            
        if d['status'] == 'downloading':
            total_bytes = d.get('total_bytes') or d.get('total_bytes_estimate')
            if total_bytes:
                downloaded_bytes = d.get('downloaded_bytes', 0)
                percentage = (downloaded_bytes / total_bytes) * 100
            elif d.get('fragment_count'):
                percentage = (d.get('fragment_index', 0) / d.get('fragment_count', 1)) * 100
            else:
                import re
                clean_percent = re.sub(r'\x1b\[[0-9;]*m', '', d.get('_percent_str', '0%')).strip().replace('%', '')
                try:
                    percentage = float(clean_percent)
                except ValueError:
                    percentage = 0.0
                    
            speed = d.get('speed', 0)
            eta = d.get('eta', 0)

            if self.progress_callback:
                self.progress_callback({
                    'status': 'downloading',
                    'percentage': percentage,
                    'speed': speed,
                    'eta': eta,
                    'filename': d.get('filename', '')
                })

        elif d['status'] == 'finished':
            if self.progress_callback:
                self.progress_callback({
                    'status': 'processing',
                    'percentage': 100,
                    'speed': 0,
                    'eta': 0,
                })

    def download(self, url, format_type='mp3', quality="Best Available"):
        self.is_downloading = True
        self.is_cancelled = False
        
        if format_type == 'mp3':
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': os.path.join(self.download_dir, '%(title)s.%(ext)s'),
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'progress_hooks': [self.progress_hook],
                'quiet': True,
                'no_warnings': True,
                'extractor_args': {'youtube': {'client': ['android', 'web']}},
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36',
                'nocheckcertificate': True
                # 'cookiesfrombrowser': ('chrome',)  # Optional: Uncomment for private Instagram reels
            }
        else:
            if quality != "Best Available" and quality.endswith('p'):
                res = quality[:-1]
                fmt_str = f'bestvideo[height<={res}]+bestaudio/best'
            else:
                fmt_str = 'bestvideo+bestaudio/best'
                
            ydl_opts = {
                'format': fmt_str,
                'merge_output_format': 'mp4',
                'outtmpl': os.path.join(self.download_dir, '%(title)s.%(ext)s'),
                'progress_hooks': [self.progress_hook],
                'quiet': True,
                'no_warnings': True,
                'extractor_args': {'youtube': {'client': ['android', 'web']}},
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36',
                'nocheckcertificate': True
                # 'cookiesfrombrowser': ('chrome',)  # Optional: Uncomment for private Instagram reels
            }

        if os.path.exists('cookies.txt'):
            ydl_opts['cookiefile'] = 'cookies.txt'

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            if self.finished_callback:
                self.finished_callback()
                
        except Exception as e:
            error_msg = str(e)
            if "cancelled" in error_msg.lower():
                if self.error_callback:
                    self.error_callback("Download cancelled by user.")
            else:
                if 'ffmpeg' in error_msg.lower() or 'ffprobe' in error_msg.lower() or 'merge' in error_msg.lower():
                    error_msg += "\n\nHINT: FFmpeg might be missing or not in your system PATH. It is required to merge MP4 files or convert to MP3."
                if self.error_callback:
                    self.error_callback(error_msg)
        finally:
            self.is_downloading = False

    def start_download_thread(self, url, format_type='mp3', quality="Best Available"):
        if self.is_downloading:
            if self.error_callback:
                self.error_callback("A download is already in progress.")
            return

        thread = threading.Thread(target=self.download, args=(url, format_type, quality), daemon=True)
        thread.start()
