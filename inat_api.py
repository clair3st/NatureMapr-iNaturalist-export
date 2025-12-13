"""iNaturalist API interaction functions."""

import time
import json
import requests
from urllib3.exceptions import ProtocolError
from pyinaturalist import create_observation, delete_observation

from config import INAT_TOKEN
from print_helpers import print_dry_run_params


def create_observation_with_retry(params, max_retries=3, dry_run=False):
    """
    Create an observation with retry logic for timeout errors.
    
    Args:
        params: Parameters for creating the observation
        max_retries: Maximum number of retry attempts (default: 3)
        dry_run: If True, use pyinaturalist's built-in dry_run mode (default: False)
    
    Returns:
        Response from create_observation
    """
    # Add dry_run to params if specified
    if dry_run:
        params['dry_run'] = True
    
    for attempt in range(max_retries):
        try:
            r = create_observation(**params)
            if dry_run:
                print_dry_run_params(params)
            return r
        except (requests.exceptions.Timeout, 
                requests.exceptions.ConnectionError,
                ProtocolError,
                TimeoutError) as e:
            # Don't retry on timeout errors in dry_run mode
            if dry_run:
                raise
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff
                print(f"Upload timeout/error, retrying in {wait_time} seconds... (attempt {attempt + 1}/{max_retries})")
                time.sleep(wait_time)
            else:
                raise Exception(f"Failed to create observation after {max_retries} attempts: {e}")
        except requests.exceptions.HTTPError as e:
            # For HTTP errors (like 422), provide detailed error information
            error_msg = str(e)
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_detail = e.response.json()
                    error_msg += f"\nResponse details: {json.dumps(error_detail, indent=2)}"
                except (ValueError, AttributeError):
                    error_msg += f"\nResponse text: {e.response.text[:500]}"
            raise Exception(f"HTTP error creating observation: {error_msg}")
        except Exception as e:
            # For other errors, don't retry
            raise


def delete_observations(observation_ids):
    """
    Delete one or more observations from iNaturalist.
    
    Args:
        observation_ids: List of observation IDs to delete
    
    Returns:
        Tuple of (success_count, fail_count)
    """
    from config import API_RATE_LIMIT_SECONDS
    
    delete_success = 0
    delete_fail = 0
    last_request_time = 0

    for oid in observation_ids:
        # Rate limiting: ensure at least API_RATE_LIMIT_SECONDS between requests
        current_time = time.time()
        time_since_last_request = current_time - last_request_time
        if time_since_last_request < API_RATE_LIMIT_SECONDS:
            sleep_time = API_RATE_LIMIT_SECONDS - time_since_last_request
            time.sleep(sleep_time)
        last_request_time = time.time()
        
        try:
            resp = delete_observation(
                observation_id=int(oid),
                access_token=INAT_TOKEN
            )
            if resp.get("id"):
                print(f"Deleted observation {oid}")
                delete_success += 1
            else:
                print(f"Failed to delete observation {oid}")
                delete_fail += 1
        except Exception as e:
            print(f"Error deleting {oid}: {e}")
            delete_fail += 1

    return delete_success, delete_fail

