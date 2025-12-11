"""Main entry point for NatureMapr to iNaturalist importer."""

import argparse
import time
import pandas as pd
from tqdm import tqdm
from config import INAT_TOKEN, API_RATE_LIMIT_SECONDS
from observation_builder import make_observation_params
from inat_api import create_observation_with_retry, delete_observations
from utils import cleanup_temp_files
from print_helpers import (
    print_delete_summary,
    print_import_start, print_import_summary,
    print_observation_created
)


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Import a NatureMapr CSV into iNaturalist."
    )

    parser.add_argument(
        "--csv",
        required=True,
        help="Path to the NatureMapr CSV export file."
    )

    parser.add_argument(
        "-n", "--dry-run",
        action="store_true",
        help="Do not upload anything; print what would happen."
    )

    parser.add_argument(
        "--delete",
        type=str,
        help="Comma-separated list of observation IDs to delete from iNaturalist."
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Only process the first N rows."
    )

    parser.add_argument(
        "--resume",
        type=int,
        default=0,
        help="Start processing at row N (0-based)."
    )

    return parser.parse_args()


def main():
    """Main program entry point."""
    args = parse_args()

    # Handle delete operation
    if args.delete:
        ids = [x.strip() for x in args.delete.split(",") if x.strip()]
        print(f"Deleting {len(ids)} observation(s): {ids}")

        delete_success, delete_fail = delete_observations(ids)
        print_delete_summary(len(ids), delete_success, delete_fail)
        return

    dry_run = args.dry_run

    # Load CSV
    df = pd.read_csv(args.csv)

    # Apply resume + limit
    if args.resume > 0:
        df = df.iloc[args.resume:]

    if args.limit is not None:
        df = df.iloc[:args.limit]

    total_rows = len(df)
    print_import_start(dry_run, total_rows, args.resume)

    created_count = 0
    failed_count = 0
    last_request_time = 0  # Track time of last API request for rate limiting

    # Process rows with progress bar
    for csv_index, row in tqdm(df.iterrows(), total=total_rows, desc="Importing observations"):
        params, temp_files = make_observation_params(row)

        # Skip if no photos and no audio
        if not params.get('photos') and not params.get('sounds'):
            print(f"Skipping CSV row {csv_index}: No photos or audio")
            cleanup_temp_files(temp_files)
            continue
        
        params["access_token"] = INAT_TOKEN

        # Rate limiting: ensure at least API_RATE_LIMIT_SECONDS between requests
        if not dry_run:
            current_time = time.time()
            time_since_last_request = current_time - last_request_time
            if time_since_last_request < API_RATE_LIMIT_SECONDS:
                sleep_time = API_RATE_LIMIT_SECONDS - time_since_last_request
                time.sleep(sleep_time)
            last_request_time = time.time()

        try:
            r = create_observation_with_retry(params, dry_run=dry_run)
            new_id = r["id"]
            created_count += 1
            print_observation_created(new_id, csv_index, dry_run)

        except Exception as e:
            failed_count += 1
            print(f"ERROR creating observation for CSV row {csv_index}: {e}")

        finally:
            cleanup_temp_files(temp_files)

    # Summary
    print_import_summary(total_rows, created_count, failed_count, dry_run)


if __name__ == "__main__":
    main()
