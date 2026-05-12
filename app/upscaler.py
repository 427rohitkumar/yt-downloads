import os
import cv2
from cv2 import dnn_superres
import numpy as np
from PIL import Image
import requests

# Model URLs
MODELS = {
    2: "https://github.com/Saafke/FSRCNN_Tensorflow/raw/master/models/FSRCNN_x2.pb",
    4: "https://github.com/Saafke/FSRCNN_Tensorflow/raw/master/models/FSRCNN_x4.pb"
}

def download_model(scale, model_path, progress_callback=None):
    url = MODELS.get(scale)
    if not url:
        raise ValueError(f"Scale {scale} is not supported.")
    
    try:
        response = requests.get(url, stream=True, timeout=10)
        response.raise_for_status()
    except (requests.exceptions.RequestException, requests.exceptions.Timeout) as e:
        if progress_callback:
            progress_callback(f"Direct download failed. Trying proxy mirror...")
        mirror_url = f"https://mirror.ghproxy.com/{url}"
        response = requests.get(mirror_url, stream=True, timeout=30)
    if response.status_code == 200:
        total_size = int(response.headers.get('content-length', 0))
        downloaded = 0
        with open(model_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0 and progress_callback:
                        percent = int((downloaded / total_size) * 100)
                        progress_callback(f"Downloading AI Model (x{scale}): {percent}%")
    else:
        raise Exception(f"Failed to download model. HTTP Status: {response.status_code}")

def upscale_image(pil_image, scale=2, progress_callback=None):
    """
    Upscales a PIL Image by the given scale using FSRCNN.
    Handles RGBA (transparency) by scaling the RGB via AI, and scaling Alpha via Lanczos.
    """
    # 1. Setup Models Directory
    models_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models")
    if not os.path.exists(models_dir):
        os.makedirs(models_dir)
        
    model_name = f"FSRCNN_x{scale}.pb"
    model_path = os.path.join(models_dir, model_name)
    
    # 2. Download model if it doesn't exist
    if not os.path.exists(model_path):
        if progress_callback:
            progress_callback(f"Downloading AI Upscale Model (x{scale})...")
        download_model(scale, model_path, progress_callback)
        
    if progress_callback:
        progress_callback(f"Upscaling to {scale}x... Please wait.")
        
    # 3. Setup OpenCV SuperRes
    sr = dnn_superres.DnnSuperResImpl_create()
    sr.readModel(model_path)
    sr.setModel("fsrcnn", scale)
    
    # 4. Process Image
    img_array = np.array(pil_image)
    
    if img_array.shape[2] == 4:
        # RGBA Image
        rgb = img_array[:, :, :3]
        alpha = img_array[:, :, 3]
        
        # Convert RGB to BGR for OpenCV
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        
        # Upscale BGR
        upscaled_bgr = sr.upsample(bgr)
        
        # Upscale Alpha using high-quality interpolation
        new_h, new_w = upscaled_bgr.shape[:2]
        upscaled_alpha = cv2.resize(alpha, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
        
        # Convert back to RGB
        upscaled_rgb = cv2.cvtColor(upscaled_bgr, cv2.COLOR_BGR2RGB)
        
        # Combine
        upscaled_rgba = np.dstack((upscaled_rgb, upscaled_alpha))
        return Image.fromarray(upscaled_rgba, 'RGBA')
        
    else:
        # RGB Image
        bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        upscaled_bgr = sr.upsample(bgr)
        upscaled_rgb = cv2.cvtColor(upscaled_bgr, cv2.COLOR_BGR2RGB)
        return Image.fromarray(upscaled_rgb, 'RGB')
