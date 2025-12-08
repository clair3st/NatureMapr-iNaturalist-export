"""Tests for utils module."""

import os
import pytest
import tempfile
from unittest.mock import patch

from utils import cleanup_temp_files


class TestCleanupTempFiles:
    """Tests for cleanup_temp_files function."""
    
    def test_cleanup_existing_files(self, temp_dir):
        """Test cleanup of existing files."""
        # Create test files
        file1 = os.path.join(temp_dir, 'test1.txt')
        file2 = os.path.join(temp_dir, 'test2.txt')
        
        with open(file1, 'w') as f:
            f.write('test')
        with open(file2, 'w') as f:
            f.write('test')
        
        assert os.path.exists(file1)
        assert os.path.exists(file2)
        
        cleanup_temp_files([file1, file2])
        
        assert not os.path.exists(file1)
        assert not os.path.exists(file2)
        
    def test_cleanup_nonexistent_files(self):
        """Test cleanup handles nonexistent files gracefully."""
        # Should not raise exception
        cleanup_temp_files(['/nonexistent/file1.txt', '/nonexistent/file2.txt'])
        
    @patch('utils.print')
    def test_cleanup_handles_permission_error(self, mock_print, temp_dir):
        """Test cleanup handles permission errors gracefully."""
        file_path = os.path.join(temp_dir, 'test.txt')
        with open(file_path, 'w') as f:
            f.write('test')
        
        # Mock os.remove to raise PermissionError
        with patch('os.remove', side_effect=PermissionError("Permission denied")):
            cleanup_temp_files([file_path])
            # Should print warning but not raise exception
            mock_print.assert_called()
            
    def test_cleanup_empty_list(self):
        """Test cleanup with empty list."""
        cleanup_temp_files([])
        # Should not raise exception

