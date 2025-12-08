"""Main entry point for NatureMapr to iNaturalist importer."""

import argparse
import pandas as pd
from tqdm import tqdm
from config import INAT_TOKEN
from observation_builder import make_observation_params
from inat_api import create_observation_with_retry, delete_observations
from utils import cleanup_temp_files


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

        print("\n=== DELETE SUMMARY ===")
        print(f"Total attempted: {len(ids)}")
        print(f"Deleted:         {delete_success}")
        print(f"Failed:          {delete_fail}")
        print("======================\n")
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

    print(f"Dry run: {dry_run}")
    print(f"Rows to process: {total_rows}")
    print(f"Starting at row: {args.resume}")

    created_count = 0
    failed_count = 0
    skipped_count = 0

    # Process rows with progress bar
    for csv_index, row in tqdm(df.iterrows(), total=total_rows, desc="Importing observations"):
        params, temp_files = make_observation_params(row)
        params["access_token"] = INAT_TOKEN

        if dry_run:
            print(f"[Dry run] Would create observation for CSV row {csv_index}")
            skipped_count += 1
            cleanup_temp_files(temp_files)
            continue

        try:
            r = create_observation_with_retry(params)
            new_id = r["id"]
            created_count += 1
            print(f"Created iNat observation {new_id} (CSV row {csv_index})")

        except Exception as e:
            failed_count += 1
            print(f"ERROR creating observation for CSV row {csv_index}: {e}")

        finally:
            cleanup_temp_files(temp_files)

    # Summary
    print("\n=== IMPORT SUMMARY ===")
    print(f"Total rows considered: {total_rows}")
    print(f"Successfully created:  {created_count}")
    print(f"Dry-run skipped:       {skipped_count}")
    print(f"Failed:                {failed_count}")
    print("======================\n")


if __name__ == "__main__":
    main()
