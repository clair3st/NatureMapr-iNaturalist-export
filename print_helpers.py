"""Helper functions for printing formatted output."""

import json


def print_delete_summary(total_attempted, deleted, failed):
    """Print summary of delete operation."""
    print("\n=== DELETE SUMMARY ===")
    print(f"Total attempted: {total_attempted}")
    print(f"Deleted:         {deleted}")
    print(f"Failed:          {failed}")
    print("======================\n")


def print_import_start(dry_run, total_rows, start_row):
    """Print import start information."""
    print(f"Dry run: {dry_run}")
    print(f"Rows to process: {total_rows}")
    print(f"Starting at row: {start_row}")


def print_import_summary(total_rows, created_count, failed_count, dry_run=False):
    """Print import summary statistics."""
    print("\n=== IMPORT SUMMARY ===")
    print(f"Total rows considered: {total_rows}")
    if dry_run:
        print(f"Dry-run processed:     {created_count}")
    else:
        print(f"Successfully created:  {created_count}")
    print(f"Failed:                {failed_count}")
    print("======================\n")


def print_observation_created(observation_id, csv_index, dry_run=False):
    """Print observation creation message."""
    if dry_run:
        print(f"[Dry run] Would create observation for CSV row {csv_index} (simulated ID: {observation_id})")
    else:
        print(f"Created iNat observation {observation_id} (CSV row {csv_index})")



def print_dry_run_params(params):
    """Print dry-run observation parameters."""
    params_copy = params.copy()
    params_copy['access_token'] = '*******'
    print("DRY RUN - Observation Parameters")
    print("="*60)
    print(json.dumps(params_copy, indent=2, default=str))
    print("="*60)
    print()
