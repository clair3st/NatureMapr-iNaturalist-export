# Tests

Unit tests for the NatureMapr to iNaturalist importer.

## Running Tests

Run all tests:
```bash
pytest
```

Run with verbose output:
```bash
pytest -v
```

Run a specific test file:
```bash
pytest tests/test_observation_builder.py
```

Run a specific test:
```bash
pytest tests/test_observation_builder.py::TestParseDatetime::test_parse_12_hour_format
```

Run with coverage:
```bash
pytest --cov=. --cov-report=html
```

## Test Structure

- `conftest.py` - Shared fixtures and pytest configuration
- `test_observation_builder.py` - Tests for observation parameter building
- `test_file_downloader.py` - Tests for file downloading functionality
- `test_inat_api.py` - Tests for iNaturalist API interactions
- `test_utils.py` - Tests for utility functions
- `test_print_helpers.py` - Tests for print helper functions
- `test_config.py` - Tests for configuration module

## Fixtures

Common fixtures available in `conftest.py`:
- `temp_dir` - Temporary directory for test files
- `sample_csv_row` - Sample CSV row data
- `sample_csv_row_with_fields` - Sample CSV row with observation fields
- `mock_env_token` - Mocked INAT_TOKEN environment variable
- `mock_download_file` - Mocked file download function

