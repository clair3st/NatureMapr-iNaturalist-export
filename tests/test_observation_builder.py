"""Tests for observation_builder module."""

import pytest
import pandas as pd
from datetime import datetime, timezone
import zoneinfo
from unittest.mock import patch, MagicMock

from observation_builder import (
    parse_datetime,
    build_observation_fields,
    make_observation_params
)
from config import OBSERVATION_TIMEZONE, OBS_FIELD_IDS


class TestParseDatetime:
    """Tests for parse_datetime function."""
    
    def test_parse_12_hour_format(self):
        """Test parsing 12-hour format with AM/PM."""
        result = parse_datetime('4/28/20', '1:51 AM')
        assert isinstance(result, datetime)
        assert result.tzinfo is not None
        
    def test_parse_24_hour_format(self):
        """Test parsing 24-hour format."""
        result = parse_datetime('5/22/12', '14:00')
        assert isinstance(result, datetime)
        assert result.tzinfo is not None
        
    def test_parse_24_hour_with_pm(self):
        """Test parsing 24-hour format with PM suffix."""
        result = parse_datetime('5/22/12', '14:00 PM')
        assert isinstance(result, datetime)
        
    def test_parse_invalid_format(self):
        """Test parsing invalid date format raises error."""
        with pytest.raises(ValueError, match="Date format not recognized"):
            parse_datetime('invalid', 'format')
            
    def test_timezone_conversion(self):
        """Test that datetime is converted to correct timezone."""
        result = parse_datetime('4/28/20', '1:51 AM')
        expected_tz = zoneinfo.ZoneInfo(OBSERVATION_TIMEZONE)
        assert result.tzinfo == expected_tz


class TestBuildObservationFields:
    """Tests for build_observation_fields function."""
    
    def test_build_fields_with_abundance(self, sample_csv_row):
        """Test building fields with abundance."""
        fields = build_observation_fields(sample_csv_row)
        assert OBS_FIELD_IDS['abundance'] in fields
        assert fields[OBS_FIELD_IDS['abundance']] == 1
        
    def test_build_fields_with_animal_health(self, sample_csv_row_with_fields):
        """Test building fields with animal health."""
        fields = build_observation_fields(sample_csv_row_with_fields)
        assert OBS_FIELD_IDS['animal_health'] in fields
        assert fields[OBS_FIELD_IDS['animal_health']] == 'Healthy'
        
    def test_build_fields_with_animal_size(self, sample_csv_row_with_fields):
        """Test building fields with animal size."""
        fields = build_observation_fields(sample_csv_row_with_fields)
        assert OBS_FIELD_IDS['animal_size'] in fields
        assert 'Animal Size: Large' in fields[OBS_FIELD_IDS['animal_size']]
        
    def test_build_fields_with_gender(self, sample_csv_row_with_fields):
        """Test building fields with gender."""
        fields = build_observation_fields(sample_csv_row_with_fields)
        assert OBS_FIELD_IDS['gender'] in fields
        assert fields[OBS_FIELD_IDS['gender']] == 'Male'
        
    def test_build_fields_empty_row(self):
        """Test building fields with empty row."""
        empty_row = pd.Series({
            'Abundance': None,
            'Animal health': None,
            'Plant health': None,
        })
        fields = build_observation_fields(empty_row)
        assert fields == {}


class TestMakeObservationParams:
    """Tests for make_observation_params function."""
    
    @patch('observation_builder.download_file')
    def test_make_params_basic(self, mock_download, sample_csv_row):
        """Test making observation parameters from basic row."""
        mock_download.return_value = '/tmp/test_image.jpg'
        
        params, temp_files = make_observation_params(sample_csv_row)
        
        assert 'species_guess' in params
        assert params['species_guess'] == 'Falco peregrinus'
        assert params['latitude'] == -35.257202
        assert params['longitude'] == 148.973602
        assert params['place_guess'] == 'Test Location'
        assert params['description'] == 'Test description'
        assert isinstance(params['observed_on_string'], datetime)
        assert len(temp_files) > 0
        
    @patch('observation_builder.download_file')
    def test_make_params_with_observation_fields(self, mock_download, sample_csv_row_with_fields):
        """Test making params with observation fields."""
        mock_download.return_value = '/tmp/test_file.jpg'
        
        params, temp_files = make_observation_params(sample_csv_row_with_fields)
        
        assert 'observation_fields' in params
        assert len(params['observation_fields']) > 0
        assert OBS_FIELD_IDS['abundance'] in params['observation_fields']
        
    @patch('observation_builder.download_file')
    def test_make_params_with_audio(self, mock_download, sample_csv_row_with_fields):
        """Test making params with audio file."""
        mock_download.return_value = '/tmp/test_audio.m4a'
        
        params, temp_files = make_observation_params(sample_csv_row_with_fields)
        
        assert len(params['sounds']) > 0
        assert len(temp_files) > 0
        
    @patch('observation_builder.download_file')
    def test_make_params_handles_download_failure(self, mock_download, sample_csv_row):
        """Test that download failures are handled gracefully."""
        mock_download.side_effect = Exception("Download failed")
        
        # Should not raise exception, just skip the image
        params, temp_files = make_observation_params(sample_csv_row)
        assert len(params['photos']) == 0

