# IT23291096 - Image Preview Test

Automated Playwright script for testing image preview detection on file converter websites.

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Google Chrome or Chromium browser

## Installation

Install the required Python packages:

```bash
pip install playwright pillow
```

Install Playwright browsers:

```bash
playwright install chromium
```

## Configuration

### Changing the Default URL

To change the target website, edit **line 10** of `image_preview_test.py`:

```python
DEFAULT_URL = "https://www.pixelssuite.com/convert-to-png"
```

Replace the URL with your desired image converter website.

### Other Configuration Options

- **Line 11**: `DEFAULT_TIMEOUT_MS = 60000` - Maximum wait time in milliseconds
- **Line 12**: `DEFAULT_SLOW_MO_MS = 0` - Slow motion delay for debugging

## Usage

### Basic Run Command

```bash
python image_preview_test.py --url "https://www.pixelssuite.com/convert-to-png" --slow-mo-ms 2000
```

### Command Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--url` | string | https://www.pixelssuite.com/convert-to-png | Target website URL |
| `--slow-mo-ms` | int | 0 | Slow motion delay in milliseconds |
| `--headless` | flag | False | Run browser in headless mode |
| `--timeout-ms` | int | 60000 | Timeout for operations in milliseconds |

### Examples

Run with default settings:
```bash
python image_preview_test.py
```

Run in headless mode:
```bash
python image_preview_test.py --headless
```

Run with slow motion for debugging:
```bash
python image_preview_test.py --slow-mo-ms 2000
```

## Output Files

| File | Description |
|------|-------------|
| `sample.png` | Auto-generated 10x10 red square test image |
| `execution_results.csv` | CSV log with columns: file_type, file_path, preview_detected, status, screenshot |
| `results/preview_pass.png` | Full-page screenshot when preview is detected |
| `results/preview_fail.png` | Full-page screenshot when preview is not detected |

## How It Works

1. Creates a simple 10x10 red square PNG image (`sample.png`)
2. Launches a Chromium browser
3. Navigates to the specified URL
4. Finds the file input element and uploads `sample.png`
5. Polls the page every 500ms checking for visible `<img>` or `<canvas>` elements
6. Takes a full-page screenshot
7. Writes results to `execution_results.csv`
8. Prints a summary to the terminal

## Project Structure

```
IT23291096/
├── image_preview_test.py    # Main automation script
├── sample.png               # Test image (auto-generated)
├── execution_results.csv    # Test results log
├── results/                 # Screenshot output folder
│   ├── preview_pass.png
│   └── preview_fail.png
├── README.md                # This file
└── .gitignore               # Git ignore rules
```

## License

This project is for educational purposes - IT23291096 University Assignment.
