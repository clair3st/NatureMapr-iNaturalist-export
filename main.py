import pandas as pd
import requests
import os
import uuid
import time
from urllib.parse import urlparse
from datetime import datetime, timezone
import zoneinfo
from pyinaturalist import create_observation
from pyinaturalist import delete_observation # in case we need to delete an observation
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from urllib3.exceptions import ProtocolError
from dotenv import load_dotenv

# Path to your CSV file
file_path = "data_files/inaturalist_test.csv"

# Read CSV into a DataFrame
df = pd.read_csv(file_path)

# iNaturalist API token from environment variable
# Set with: export INAT_TOKEN=your_token_here
load_dotenv()
token = os.environ.get('INAT_TOKEN')
if not token:
    raise RuntimeError("Environment variable INAT_TOKEN is not set. See README for setup.")

# Create tmp_attachments folder if it doesn't exist
tmp_attachments_dir = "tmp_attachments"
os.makedirs(tmp_attachments_dir, exist_ok=True)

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
        download_dir = tmp_attachments_dir
    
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

def make_observation_params(row):
    """
    Extracts the data to store in the observation from the dataframes table row
    and transforms it into a dictionary structure
    """ 

    date_str = "{} {}".format(row['Recorded Date Utc'], row['Recorded Time Utc'])
    
    dt_utc = ''
    formats = [ 
        "%m/%d/%y %I:%M %p",  # 12-hour format (with AM/PM)
        "%m/%d/%y %H:%M",
        "%m/%d/%y %H:%M %p"     # 24-hour format with AM/PM
    ]

    for fmt in formats:
        try:
            dt_utc = datetime.strptime(date_str, fmt)
            break
        except ValueError:
            continue

    if dt_utc == '':
      raise ValueError(f"Date format not recognized: {date_str}")
    
    
    dt_utc = dt_utc.replace(tzinfo=timezone.utc)
    local_zone = zoneinfo.ZoneInfo("Australia/Sydney")
    dt_local = dt_utc.astimezone(local_zone)
    
    photos = []
    temp_files = []  # Track temporary files for cleanup
    audio = []

    # for i in range(1,6):
    #     value = row['Image'+str(i)]
    #     if pd.isnull(value):   # stop if value is nan, none, or empty
    #         break
        
    #     try:
    #         file_path = download_file(value, tmp_attachments_dir, default_ext='.jpg')
    #         photos.append(file_path)
    #         temp_files.append(file_path)
    #     except Exception as e:
    #         print(f"Warning: Could not download image {value}: {e}")
            # Skip this image if download fails

    for i in range(1,6):
        file_url = row['Image'+str(i)]
        if pd.isnull(file_url):
            break
        else:
            photos.append(file_url)

    if not pd.isnull(row['Audio']):
        try:
            file_path = download_file(row['Audio'], tmp_attachments_dir, default_ext='.m4a')
            audio.append(file_path)
            temp_files.append(file_path)
        except Exception as e:
            print(f"Warning: Could not download audio {row['Audio']}: {e}")
    
    # Dictionary structure of the params we want to send along
    params = {
          'species_guess': row['Scientific Name'],
          'observed_on_string': dt_local,
          'time_zone': "Australia/Sydney",
          'latitude': row['Lat'],
          'longitude': row['Long'],
          'positional_accuracy': 100,
          'place_guess': row['Place'],
          'description': '' if pd.isnull(row['Description Public']) else row['Description Public'],
          'observation_fields': {},
          'tag_list': 'NatureMapr, claire_import',
        #   'dry_run': True,
          'photos': photos,
          'sounds': audio
    }
    if not pd.isnull(row['Abundance']):
      params['observation_fields'][647] = row['Abundance']

    if not pd.isnull(row['Animal health']):
      params['observation_fields'][443] = row['Animal health']
      
    if not pd.isnull(row['Plant health']):
      params['observation_fields'][443]= row['Plant health']
      
    if not pd.isnull(row['Animal size']):
      params['observation_fields'][779] = 'Animal Size: ' + row['Animal size']
      
    if not pd.isnull(row['Circumference of trunk']):
        params['observation_fields'][779] = 'Trunk Circumference: ' + row['Circumference of trunk']

    if not pd.isnull(row['Plant height']):
      params['observation_fields'][779] = 'Plant height: ' + row['Plant height']

    if not pd.isnull(row['Flower size']):
      params['observation_fields'][779] = 'Flower size: ' + row['Flower size']

    if not pd.isnull(row['Gender']):
      params['observation_fields'][41] = row['Gender']

    return params, temp_files

def cleanup_temp_files(temp_files):
  """
  Cleans up temporary files after an observation is created
  """
  for temp_file in temp_files:
    try:
      if os.path.exists(temp_file):
        os.remove(temp_file)
    except Exception as e:
      print(f"Warning: Could not delete temporary file {temp_file}: {e}")

def create_observation_with_retry(params, max_retries=3):
    """
    Create an observation with retry logic for timeout errors.
    
    Args:
        params: Parameters for creating the observation
        max_retries: Maximum number of retry attempts (default: 3)
    
    Returns:
        Response from create_observation
    """
    for attempt in range(max_retries):
        try:
            r = create_observation(**params)
            return r
        except (requests.exceptions.Timeout, 
                requests.exceptions.ConnectionError,
                ProtocolError,
                TimeoutError) as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff
                print(f"Upload timeout/error, retrying in {wait_time} seconds... (attempt {attempt + 1}/{max_retries})")
                time.sleep(wait_time)
            else:
                raise Exception(f"Failed to create observation after {max_retries} attempts: {e}")
        except Exception as e:
            # For other errors, don't retry
            raise

for index, row in df.iterrows():
    # Prepare the parameters for creating an observation with the iNaturalist API
    params, temp_files = make_observation_params(row)
    params['access_token'] = token
    print(params)

    # try:
    r = create_observation_with_retry(params)
    new_observation_id = r['id']
    print("Created new iNaturalist observation, id: {}, count: {}".format(new_observation_id, index))
    break 
    # except Exception as e:
    #     print(f"Error creating observation for row {index}: {e}")
    #     continue
    # finally:
    #     cleanup_temp_files(temp_files)

