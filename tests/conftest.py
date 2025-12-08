"""Pytest configuration and shared fixtures."""

import os
import tempfile
import pytest
import pandas as pd
from unittest.mock import Mock, patch


@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def sample_csv_row():
    """Create a sample CSV row for testing."""
    return pd.Series({
        'Scientific Name': 'Falco peregrinus',
        'Recorded Date Utc': '4/28/20',
        'Recorded Time Utc': '1:51 AM',
        'Place': 'Test Location',
        'Lat': -35.257202,
        'Long': 148.973602,
        'Description Public': 'Test description',
        'Image1': 'https://example.com/image1.jpg',
        'Image2': 'https://example.com/image2.jpg',
        'Image3': None,  # Explicitly set to None to stop loop
        'Image4': None,
        'Image5': None,
        'Audio': None,
        'Abundance': 1,
        'Animal health': None,
        'Plant health': None,
        'Animal size': None,
        'Circumference of trunk': None,
        'Plant height': None,
        'Flower size': None,
        'Gender': None,
    })


@pytest.fixture
def sample_csv_row_with_fields():
    """Create a sample CSV row with observation fields."""
    return pd.Series({
        'Scientific Name': 'Podargus strigoides',
        'Recorded Date Utc': '5/22/12',
        'Recorded Time Utc': '14:00',
        'Place': 'Hawker, ACT',
        'Lat': -35.251566,
        'Long': 149.036698,
        'Description Public': 'Test observation',
        'Image1': 'https://example.com/photo.jpg',
        'Image2': None,  # Explicitly set to None to stop loop
        'Image3': None,
        'Image4': None,
        'Image5': None,
        'Audio': 'https://example.com/audio.m4a',
        'Abundance': 5,
        'Animal health': 'Healthy',
        'Animal size': 'Large',
        'Gender': 'Male',
    })


@pytest.fixture
def mock_env_token(monkeypatch):
    """Mock INAT_TOKEN environment variable."""
    monkeypatch.setenv('INAT_TOKEN', 'test_token_12345')
    yield 'test_token_12345'


@pytest.fixture
def mock_download_file():
    """Mock file download function."""
    with patch('file_downloader.download_file') as mock:
        mock.return_value = '/tmp/test_file.jpg'
        yield mock

