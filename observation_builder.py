"""Build observation parameters from CSV row data."""

import pandas as pd
from datetime import datetime, timezone
import zoneinfo

from config import TMP_ATTACHMENTS_DIR, OBSERVATION_TIMEZONE, OBS_FIELD_IDS, DEFAULT_TAGS
from file_downloader import download_file


def parse_datetime(date_str, time_str):
    """
    Parse date and time strings into a datetime object.
    
    Args:
        date_str: Date string (e.g., "4/28/20")
        time_str: Time string (e.g., "1:51 AM" or "14:00")
    
    Returns:
        datetime object in UTC
    """
    combined = "{} {}".format(date_str, time_str)
    
    formats = [
        "%m/%d/%y %I:%M %p",  # 12-hour format (with AM/PM)
        "%m/%d/%y %H:%M",
        "%m/%d/%y %H:%M %p"    # 24-hour format with AM/PM
    ]

    dt_utc = None
    for fmt in formats:
        try:
            dt_utc = datetime.strptime(combined, fmt)
            break
        except ValueError:
            continue

    if dt_utc is None:
        raise ValueError(f"Date format not recognized: {combined}")
    
    dt_utc = dt_utc.replace(tzinfo=timezone.utc)
    local_zone = zoneinfo.ZoneInfo(OBSERVATION_TIMEZONE)
    dt_local = dt_utc.astimezone(local_zone)
    
    return dt_local


def download_media(row):
    """
    Download images and audio from URLs.
    
    Args:
        row: pandas Series row from CSV
    
    Returns:
        Tuple of (photos list, audio list, temp_files list)
    """
    photos = []
    temp_files = []
    audio = []

    # Download images
    for i in range(1, 6):
        image_key = 'Image' + str(i)
        if image_key not in row:
            break
        value = row[image_key]
        if pd.isnull(value):
            break
        
        try:
            file_path = download_file(value, TMP_ATTACHMENTS_DIR, default_ext='.jpg')
            photos.append(file_path)
            temp_files.append(file_path)
        except Exception as e:
            print(f"Warning: Could not download image {value}: {e}")

    # Download audio
    if not pd.isnull(row['Audio']):
        try:
            file_path = download_file(row['Audio'], TMP_ATTACHMENTS_DIR, default_ext='.m4a')
            audio.append(file_path)
            temp_files.append(file_path)
        except Exception as e:
            print(f"Warning: Could not download audio {row['Audio']}: {e}")

    return photos, audio, temp_files


def build_observation_fields(row):
    """
    Build observation_fields dictionary from row data.
    
    Args:
        row: pandas Series row from CSV
    
    Returns:
        Dictionary of observation field values
    """
    fields = {}
    
    if not pd.isnull(row.get('Abundance')):
        fields[OBS_FIELD_IDS['abundance']] = row['Abundance']

    if not pd.isnull(row.get('Animal health')):
        fields[OBS_FIELD_IDS['animal_health']] = row['Animal health']
        
    if not pd.isnull(row.get('Plant health')):
        fields[OBS_FIELD_IDS['plant_health']] = row['Plant health']
        
    if not pd.isnull(row.get('Animal size')):
        fields[OBS_FIELD_IDS['animal_size']] = 'Animal Size: ' + str(row['Animal size'])
        
    if not pd.isnull(row.get('Circumference of trunk')):
        fields[OBS_FIELD_IDS['circumference_trunk']] = 'Trunk Circumference: ' + str(row['Circumference of trunk'])

    if not pd.isnull(row.get('Plant height')):
        fields[OBS_FIELD_IDS['plant_height']] = 'Plant height: ' + str(row['Plant height'])

    if not pd.isnull(row.get('Flower size')):
        fields[OBS_FIELD_IDS['flower_size']] = 'Flower size: ' + str(row['Flower size'])

    if not pd.isnull(row.get('Gender')):
        fields[OBS_FIELD_IDS['gender']] = row['Gender']

    return fields


def make_observation_params(row):
    """
    Extract data from a CSV row and transform it into observation parameters.
    
    Args:
        row: pandas Series row from CSV
    
    Returns:
        Tuple of (params dictionary, temp_files list)
    """
    # Parse datetime
    dt_local = parse_datetime(row['Recorded Date Utc'], row['Recorded Time Utc'])
    
    # Download media files
    photos, audio, temp_files = download_media(row)
    
    # Build observation fields
    observation_fields = build_observation_fields(row)
    
    # Build parameters dictionary
    params = {
        'species_guess': row['Scientific Name'],
        'observed_on_string': dt_local,
        'time_zone': OBSERVATION_TIMEZONE,
        'latitude': row['Lat'],
        'longitude': row['Long'],
        'positional_accuracy': 100,
        'place_guess': row['Place'],
        'description': '' if pd.isnull(row.get('Description Public')) else row['Description Public'],
        'observation_fields': observation_fields,
        'tag_list': DEFAULT_TAGS,
        'photos': photos,
        'sounds': audio
    }

    return params, temp_files

