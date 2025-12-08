"""File downloading functionality with retry logic."""

import os
import uuid
import time
import requests
from urllib.parse import urlparse
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from urllib3.exceptions import ProtocolError

from config import TMP_ATTACHMENTS_DIR


def download_file(url, download_dir=None, default_ext='.jpg', max_retries=3, timeout=60):
    """
    Download a file (image or audio) from a URL to tmp_attachments folder.
    Includes retry logic and timeout handling.
    
    Args:
        url: URL of the file to download
        download_dir: Directory to save the file in (default: tmp_attachments folder)
        default_ext: Default extension if none found in URL (default: '.jpg')
        max_retries: Maximum number of retry attempts (default: 3)
        timeout: Timeout in seconds for the request (default: 60)
    
    Returns:
        Path to the downloaded file
    """
    if download_dir is None:
        download_dir = TMP_ATTACHMENTS_DIR
    
    # Ensure the directory exists
    os.makedirs(download_dir, exist_ok=True)
    
    # Get file extension from URL
    parsed = urlparse(url)
    path = parsed.path
    ext = os.path.splitext(path)[1]
    
    # If no extension found, use default
    if not ext:
        ext = default_ext
    # Ensure extension starts with a dot
    elif not ext.startswith('.'):
        ext = '.' + ext
    
    # Create a unique filename
    filename = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join(download_dir, filename)
    
    # Download with retry logic
    for attempt in range(max_retries):
        try:
            # Create a session with retry strategy
            session = requests.Session()
            retry_strategy = Retry(
                total=3,
                backoff_factor=1,
                status_forcelist=[429, 500, 502, 503, 504],
            )
            adapter = HTTPAdapter(max_retries=retry_strategy)
            session.mount("http://", adapter)
            session.mount("https://", adapter)
            
            # Download the file with timeout
            response = session.get(url, stream=True, timeout=timeout)
            response.raise_for_status()
            
            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            return file_path
            
        except (requests.exceptions.Timeout, 
                requests.exceptions.ConnectionError,
                ProtocolError,
                TimeoutError) as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff
                print(f"Download timeout/error for {url}, retrying in {wait_time} seconds... (attempt {attempt + 1}/{max_retries})")
                time.sleep(wait_time)
            else:
                raise Exception(f"Failed to download {url} after {max_retries} attempts: {e}")
        except Exception as e:
            # Clean up partial file if it exists
            if os.path.exists(file_path):
                os.remove(file_path)
            raise

