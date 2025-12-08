"""Tests for file_downloader module."""

import os
import pytest
import tempfile
from unittest.mock import patch, Mock, MagicMock
import requests

from file_downloader import download_file


class TestDownloadFile:
    """Tests for download_file function."""
    
    @patch('file_downloader.requests.Session')
    def test_download_success(self, mock_session_class, temp_dir):
        """Test successful file download."""
        # Setup mock response
        mock_response = Mock()
        mock_response.raise_for_status = Mock()
        mock_response.iter_content = Mock(return_value=[b'fake image data'])
        
        mock_session = Mock()
        mock_session.get.return_value = mock_response
        mock_session_class.return_value = mock_session
        
        url = 'https://example.com/image.jpg'
        result = download_file(url, download_dir=temp_dir)
        
        assert os.path.exists(result)
        assert result.endswith('.jpg')
        mock_session.get.assert_called_once()
        
    @patch('file_downloader.requests.Session')
    def test_download_with_default_extension(self, mock_session_class, temp_dir):
        """Test download with default extension when URL has no extension."""
        mock_response = Mock()
        mock_response.raise_for_status = Mock()
        mock_response.iter_content = Mock(return_value=[b'data'])
        
        mock_session = Mock()
        mock_session.get.return_value = mock_response
        mock_session_class.return_value = mock_session
        
        url = 'https://example.com/image'
        result = download_file(url, download_dir=temp_dir, default_ext='.jpg')
        
        assert result.endswith('.jpg')
        
    @patch('file_downloader.requests.Session')
    def test_download_retry_on_timeout(self, mock_session_class, temp_dir):
        """Test that download retries on timeout."""
        mock_session = Mock()
        # First call times out, second succeeds
        mock_session.get.side_effect = [
            requests.exceptions.Timeout("Timeout"),
            Mock(raise_for_status=Mock(), iter_content=Mock(return_value=[b'data']))
        ]
        mock_session_class.return_value = mock_session
        
        url = 'https://example.com/image.jpg'
        result = download_file(url, download_dir=temp_dir, max_retries=2)
        
        assert mock_session.get.call_count == 2
        assert os.path.exists(result)
        
    @patch('file_downloader.requests.Session')
    def test_download_fails_after_max_retries(self, mock_session_class, temp_dir):
        """Test that download raises exception after max retries."""
        mock_session = Mock()
        mock_session.get.side_effect = requests.exceptions.Timeout("Timeout")
        mock_session_class.return_value = mock_session
        
        url = 'https://example.com/image.jpg'
        with pytest.raises(Exception, match="Failed to download"):
            download_file(url, download_dir=temp_dir, max_retries=2)
            
    @patch('file_downloader.requests.Session')
    def test_download_creates_directory(self, mock_session_class):
        """Test that download creates directory if it doesn't exist."""
        with tempfile.TemporaryDirectory() as base_dir:
            new_dir = os.path.join(base_dir, 'new_subdir')
            
            mock_response = Mock()
            mock_response.raise_for_status = Mock()
            mock_response.iter_content = Mock(return_value=[b'data'])
            
            mock_session = Mock()
            mock_session.get.return_value = mock_response
            mock_session_class.return_value = mock_session
            
            url = 'https://example.com/image.jpg'
            result = download_file(url, download_dir=new_dir)
            
            assert os.path.exists(new_dir)
            assert os.path.exists(result)

