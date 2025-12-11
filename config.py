"""Configuration and environment setup for NatureMapr to iNaturalist importer."""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# iNaturalist API token
INAT_TOKEN = os.environ.get('INAT_TOKEN')
if not INAT_TOKEN:
    raise RuntimeError("Environment variable INAT_TOKEN is not set. See README for setup.")

# Temporary attachments directory
TMP_ATTACHMENTS_DIR = "tmp_attachments"
os.makedirs(TMP_ATTACHMENTS_DIR, exist_ok=True)

# Timezone for observations
OBSERVATION_TIMEZONE = "Australia/Sydney"

# Observation field IDs
OBS_FIELD_IDS = {
    'abundance': 647,
    'animal_health': 443,
    'plant_health': 443,
    'animal_size': 779,
    'circumference_trunk': 779,
    'plant_height': 779,
    'flower_size': 779,
    'gender': 41,
    'depth': 143
}

# Default tags
DEFAULT_TAGS = 'NatureMapr, claire_import'

# Rate limiting - iNaturalist API requirement: 1 request per second
API_RATE_LIMIT_SECONDS = 1.0  # Minimum seconds between API requests

