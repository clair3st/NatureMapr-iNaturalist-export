# NatureMapr → iNaturalist uploader

## Setup
- Create a virtual environment:
  - `python3 -m venv venv`
- Activate it:
  - `source venv/bin/activate`
- Install dependencies:
  - `pip install -r requirements.txt`

## Configuration
- CSV path is set in `main.py` (`file_path = "NatureMapr-obs.csv"`). Adjust if needed.
- Get your iNaturalist API token from: `https://www.inaturalist.org/users/api_token`
- Set it as an environment variable before running:
  - macOS/Linux (bash/zsh):
    - `export INAT_TOKEN=your_token_here`
  - Windows (PowerShell):
    - `$Env:INAT_TOKEN = "your_token_here"`
- Downloads of images/audio are saved to `tmp_attachments/` and cleaned up after each upload.
- Optional: enable dry run by uncommenting `'dry_run': True` in the params block to test without creating observations.

## CSV expectations from NatureMapr export
The script expects columns with these names (minimum):
- `Scientific Name`
- `Recorded Date Utc` (e.g., 4/28/20)
- `Recorded Time Utc` (supports 12-hour like `1:51 AM` and 24-hour like `14:00`)
- `Place`
- `Lat`, `Long`
- Image URLs: `Image1` … `Image5` (any missing/blank values are skipped)
- Optional audio URL: `Audio`
- Optional observation fields (if present, added when non-empty): `Abundance`, `Animal health`, `Plant health`, `Animal size`, `Circumference of trunk`, `Plant height`, `Flower size`, `Gender`

Notes:
- Timezone is converted to `Australia/Sydney` before sending to iNaturalist.
- Photos and sounds can be URLs or file paths; URLs are downloaded automatically.

## Run
With the venv active and `requirements.txt` installed:

```bash
python main.py
```

On success you will see: `Created new iNaturalist observation, id: <ID>`.

## Troubleshooting
- Timeouts on upload/download: the script retries with exponential backoff. If needed, increase the `timeout` (seconds) or `max_retries` in `download_file()` and `create_observation_with_retry()`.
- Bad/missing media URLs: the script will warn and skip any that fail to download.
- Date parsing errors: ensure `Recorded Date Utc` and `Recorded Time Utc` are in supported formats noted above.

## Development
- Dependencies are pinned in `requirements.txt`. To refresh from your environment: `pip freeze > requirements.txt`.


## References
https://medium.com/@johannes.t.klein/how-to-upload-many-observations-to-inaturalist-at-once-baf5b7eb113a
https://github.com/pyinat/pyinaturalist/blob/main/pyinaturalist/rest_api.py
https://pyinaturalist.readthedocs.io/en/stable/#quickstart