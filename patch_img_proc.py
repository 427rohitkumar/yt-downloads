import os
import requests

def patch_img_proc():
    with open('app/image_processor.py', 'r', encoding='utf-8') as f:
        code = f.read()
        
    if 'def ensure_u2net_model' not in code:
        new_logic = """import os
import requests

def ensure_u2net_model(progress_callback=None):
    model_dir = os.path.expanduser('~/.u2net')
    model_path = os.path.join(model_dir, 'u2net.onnx')
    
    if os.path.exists(model_path):
        return
        
    if not os.path.exists(model_dir):
        os.makedirs(model_dir)
        
    url = "https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net.onnx"
    mirror_url = "https://mirror.ghproxy.com/" + url
    
    if progress_callback:
        progress_callback("Downloading AI Background Model (~170MB)...")
        
    try:
        response = requests.get(url, stream=True, timeout=10)
        response.raise_for_status()
    except (requests.exceptions.RequestException, requests.exceptions.Timeout):
        if progress_callback:
            progress_callback("Direct download failed. Trying proxy mirror...")
        response = requests.get(mirror_url, stream=True, timeout=30)
        
    if response.status_code == 200:
        total_size = int(response.headers.get('content-length', 0))
        downloaded = 0
        with open(model_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if progress_callback:
                        if total_size > 0:
                            percent = int((downloaded / total_size) * 100)
                            progress_callback(f"Downloading AI BG Model: {percent}%")
                        else:
                            mb = downloaded / (1024 * 1024)
                            progress_callback(f"Downloading AI BG Model: {mb:.1f} MB...")
    else:
        raise Exception(f"Failed to download u2net model. HTTP Status: {response.status_code}")

def process_background_removal"""
        code = code.replace("def process_background_removal", new_logic)
        
        with open('app/image_processor.py', 'w', encoding='utf-8') as f:
            f.write(code)

patch_img_proc()
