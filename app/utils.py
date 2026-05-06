import os

def ensure_directories_exist(base_dir):
    """Ensure downloads and logs directories exist."""
    downloads_dir = os.path.join(base_dir, 'downloads')
    logs_dir = os.path.join(base_dir, 'logs')
    os.makedirs(downloads_dir, exist_ok=True)
    os.makedirs(logs_dir, exist_ok=True)
    return downloads_dir, logs_dir

def format_speed(speed_bytes):
    """Format speed in bytes/s to a readable string."""
    if speed_bytes is None:
        return "0 B/s"
    speed = float(speed_bytes)
    for unit in ['B/s', 'KB/s', 'MB/s', 'GB/s']:
        if speed < 1024.0:
            return f"{speed:.2f} {unit}"
        speed /= 1024.0
    return f"{speed:.2f} TB/s"

def format_time(seconds):
    """Format seconds into HH:MM:SS or MM:SS."""
    if seconds is None:
        return "00:00"
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    if h > 0:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"
