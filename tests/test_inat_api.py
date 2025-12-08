"""Tests for inat_api module."""

import pytest
import time
from unittest.mock import patch, Mock, MagicMock
import requests
from urllib3.exceptions import ProtocolError

from inat_api import create_observation_with_retry, delete_observations


class TestCreateObservationWithRetry:
    """Tests for create_observation_with_retry function."""
    
    @patch('inat_api.create_observation')
    def test_create_success(self, mock_create):
        """Test successful observation creation."""
        mock_response = {'id': 12345}
        mock_create.return_value = mock_response
        
        params = {'species_guess': 'Test species'}
        result = create_observation_with_retry(params)
        
        assert result == mock_response
        mock_create.assert_called_once_with(**params)
        
    @patch('inat_api.create_observation')
    def test_create_with_dry_run(self, mock_create):
        """Test observation creation with dry_run flag."""
        mock_response = {'id': 12345}
        mock_create.return_value = mock_response
        
        params = {'species_guess': 'Test species'}
        result = create_observation_with_retry(params, dry_run=True)
        
        assert 'dry_run' in params
        assert params['dry_run'] is True
        mock_create.assert_called_once()
        
    @patch('inat_api.create_observation')
    @patch('time.sleep')
    def test_create_retry_on_timeout(self, mock_sleep, mock_create):
        """Test that creation retries on timeout."""
        # First call times out, second succeeds
        mock_create.side_effect = [
            requests.exceptions.Timeout("Timeout"),
            {'id': 12345}
        ]
        
        params = {'species_guess': 'Test species'}
        result = create_observation_with_retry(params, max_retries=2)
        
        assert mock_create.call_count == 2
        assert result == {'id': 12345}
        mock_sleep.assert_called_once()
        
    @patch('inat_api.create_observation')
    def test_create_fails_after_max_retries(self, mock_create):
        """Test that creation raises exception after max retries."""
        mock_create.side_effect = requests.exceptions.Timeout("Timeout")
        
        params = {'species_guess': 'Test species'}
        with pytest.raises(Exception, match="Failed to create observation"):
            create_observation_with_retry(params, max_retries=2)
            
    @patch('inat_api.create_observation')
    def test_create_no_retry_on_other_errors(self, mock_create):
        """Test that non-timeout errors don't retry."""
        mock_create.side_effect = ValueError("Invalid parameter")
        
        params = {'species_guess': 'Test species'}
        with pytest.raises(ValueError):
            create_observation_with_retry(params, max_retries=3)
        
        # Should only be called once (no retries)
        assert mock_create.call_count == 1


class TestDeleteObservations:
    """Tests for delete_observations function."""
    
    @patch('inat_api.delete_observation')
    @patch('time.sleep')
    def test_delete_success(self, mock_sleep, mock_delete):
        """Test successful deletion."""
        mock_delete.return_value = {'id': 12345}
        
        result_success, result_fail = delete_observations([12345, 67890])
        
        assert result_success == 2
        assert result_fail == 0
        assert mock_delete.call_count == 2
        
    @patch('inat_api.delete_observation')
    @patch('time.sleep')
    def test_delete_partial_failure(self, mock_sleep, mock_delete):
        """Test deletion with some failures."""
        def side_effect(observation_id, access_token):
            if observation_id == 12345:
                return {'id': 12345}
            else:
                return {}  # Failed deletion
                
        mock_delete.side_effect = side_effect
        
        result_success, result_fail = delete_observations([12345, 67890])
        
        assert result_success == 1
        assert result_fail == 1
        
    @patch('inat_api.delete_observation')
    @patch('time.sleep')
    def test_delete_with_exception(self, mock_sleep, mock_delete):
        """Test deletion handles exceptions."""
        mock_delete.side_effect = Exception("API Error")
        
        result_success, result_fail = delete_observations([12345])
        
        assert result_success == 0
        assert result_fail == 1
        
    @patch('inat_api.delete_observation')
    @patch('time.sleep')
    def test_delete_rate_limiting(self, mock_sleep, mock_delete):
        """Test that deletions respect rate limiting."""
        mock_delete.return_value = {'id': 12345}
        
        delete_observations([12345, 67890, 11111])
        
        # Should sleep between requests (3 requests = 2 sleeps)
        assert mock_sleep.call_count == 2

