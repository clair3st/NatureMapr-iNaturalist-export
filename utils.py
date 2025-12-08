"""Utility functions for file cleanup and other helpers."""

import os


def cleanup_temp_files(temp_files):
    """
    Cleans up temporary files after an observation is created.
    
    Args:
        temp_files: List of file paths to delete
    """
    for temp_file in temp_files:
        try:
            if os.path.exists(temp_file):
                os.remove(temp_file)
        except Exception as e:
            print(f"Warning: Could not delete temporary file {temp_file}: {e}")

