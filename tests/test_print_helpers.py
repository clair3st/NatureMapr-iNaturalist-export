"""Tests for print_helpers module."""

import pytest
from unittest.mock import patch
import json

from print_helpers import (
    print_delete_summary,
    print_import_start,
    print_import_summary,
    print_observation_created,
    print_dry_run_params
)


class TestPrintHelpers:
    """Tests for print helper functions."""
    
    @patch('builtins.print')
    def test_print_delete_summary(self, mock_print):
        """Test print_delete_summary function."""
        print_delete_summary(10, 8, 2)
        
        assert mock_print.call_count == 5  # Header, 3 lines, footer
        calls = [str(call) for call in mock_print.call_args_list]
        assert any('DELETE SUMMARY' in str(call) for call in calls)
        assert any('Total attempted: 10' in str(call) for call in calls)
        
    @patch('builtins.print')
    def test_print_import_start(self, mock_print):
        """Test print_import_start function."""
        print_import_start(False, 100, 0)
        
        assert mock_print.call_count == 3
        calls = [str(call) for call in mock_print.call_args_list]
        assert any('Dry run: False' in str(call) for call in calls)
        assert any('Rows to process: 100' in str(call) for call in calls)
        
    @patch('builtins.print')
    def test_print_import_summary(self, mock_print):
        """Test print_import_summary function."""
        print_import_summary(100, 95, 5, False)
        
        assert mock_print.call_count == 5
        calls = [str(call) for call in mock_print.call_args_list]
        assert any('IMPORT SUMMARY' in str(call) for call in calls)
        assert any('Successfully created:  95' in str(call) for call in calls)
        
    @patch('builtins.print')
    def test_print_import_summary_dry_run(self, mock_print):
        """Test print_import_summary with dry_run."""
        print_import_summary(100, 95, 5, True)
        
        calls = [str(call) for call in mock_print.call_args_list]
        assert any('Dry-run processed' in str(call) for call in calls)
        
    @patch('builtins.print')
    def test_print_observation_created(self, mock_print):
        """Test print_observation_created function."""
        print_observation_created(12345, 0, False)
        
        assert mock_print.call_count == 1
        assert '12345' in str(mock_print.call_args)
        assert 'CSV row 0' in str(mock_print.call_args)
        
    @patch('builtins.print')
    def test_print_observation_created_dry_run(self, mock_print):
        """Test print_observation_created with dry_run."""
        print_observation_created(12345, 0, True)
        
        calls = [str(call) for call in mock_print.call_args_list]
        assert any('Dry run' in str(call) for call in calls)
        
    @patch('builtins.print')
    def test_print_dry_run_params(self, mock_print):
        """Test print_dry_run_params function."""
        params = {
            'species_guess': 'Test species',
            'access_token': 'secret_token',
            'latitude': -35.0,
            'longitude': 149.0
        }
        
        print_dry_run_params(params)
        
        # Should print header, params, and footer
        assert mock_print.call_count >= 3
        calls = [str(call) for call in mock_print.call_args_list]
        # Check that access_token is masked
        assert any('*******' in str(call) for call in calls)
        # Check that params are printed as JSON
        assert any('species_guess' in str(call) for call in calls)

