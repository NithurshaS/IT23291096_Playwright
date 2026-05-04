"""
Image Preview Test Script - IT23291096
Tests if a PNG file preview is displayed after uploading to a converter website.
Uses Playwright for browser automation.
"""

import argparse
import csv
import os
DEFAULT_URL = "https://www.pixelssuite.com/convert-to-png"
DEFAULT_TIMEOUT_MS = 60000
DEFAULT_SLOW_MO_MS = 0
import time
from pathlib import Path
from playwright.sync_api import sync_playwright


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Test PNG file preview detection on image converter websites"
    )
    parser.add_argument(
        "--url",
        type=str,
        default=DEFAULT_URL,
        help=f"URL of the image converter website (default: {DEFAULT_URL})"
    )
    parser.add_argument(
        "--slow-mo-ms",
        type=int,
        default=DEFAULT_SLOW_MO_MS,
        help=f"Slow motion delay in milliseconds (default: {DEFAULT_SLOW_MO_MS})"
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        default=False,
        help="Run browser in headless mode (default: False)"
    )
    parser.add_argument(
        "--timeout-ms",
        type=int,
        default=DEFAULT_TIMEOUT_MS,
        help=f"Timeout in milliseconds for operations (default: {DEFAULT_TIMEOUT_MS})"
    )
    return parser.parse_args()


def create_sample_png():
    """Create a simple 10x10 red square PNG using PIL/Pillow."""
    from PIL import Image
    
    script_dir = Path(__file__).parent
    sample_path = script_dir / "sample.png"
    
    # Create a 10x10 red square image
    img = Image.new("RGB", (10, 10), color=(255, 0, 0))
    img.save(sample_path, "PNG")
    
    return sample_path


def check_preview_appeared(page, timeout_ms):
    """
    Poll the page every 500ms to check if any visible <img> or <canvas> 
    element appeared after upload (indicating a preview).
    """
    start_time = time.time()
    timeout_sec = timeout_ms / 1000
    
    while (time.time() - start_time) < timeout_sec:
        # Check for visible img elements with src attribute (excluding empty or placeholder)
        img_elements = page.query_selector_all("img")
        for img in img_elements:
            if img.is_visible():
                src = img.get_attribute("src")
                # Check if the image has actual content (data URL or valid src)
                if src and (src.startswith("data:") or src.startswith("blob:") or "upload" in src.lower()):
                    return True
        
        # Check for visible canvas elements
        canvas_elements = page.query_selector_all("canvas")
        for canvas in canvas_elements:
            if canvas.is_visible():
                # Check if canvas has dimensions (indicating it's being used)
                box = canvas.bounding_box()
                if box and box["width"] > 0 and box["height"] > 0:
                    return True
        
        # Poll every 500ms
        time.sleep(0.5)
    
    return False


def write_result_to_csv(csv_path, file_type, file_path, preview_detected, status, screenshot):
    """Write a single row to the execution results CSV file."""
    file_exists = os.path.exists(csv_path)
    
    with open(csv_path, "a", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        if not file_exists:
            writer.writerow(["file_type", "file_path", "preview_detected", "status", "screenshot"])
        writer.writerow([file_type, file_path, preview_detected, status, screenshot])


def print_summary(png_path, preview_detected, status, screenshot_path):
    """Print a formatted summary block to the terminal."""
    print("\n" + "=" * 10 + " TEST RESULT " + "=" * 10)
    print(f"PNG file        : {png_path}")
    print(f"Preview detected: {preview_detected}")
    print(f"Status          : {status}")
    print(f"Screenshot      : {screenshot_path}")


def main():
    """Main function to run the image preview test."""
    args = parse_arguments()
    
    # Setup paths
    script_dir = Path(__file__).parent
    results_dir = script_dir / "results"
    results_dir.mkdir(exist_ok=True)
    csv_path = script_dir / "execution_results.csv"
    
    # Ensure sample.png exists
    sample_path = create_sample_png()
    
    browser = None
    playwright = None
    preview_detected = False
    status = "FAIL"
    screenshot_path = ""
    
    try:
        # Start Playwright
        playwright = sync_playwright().start()
        
        # Launch browser with specified options
        browser = playwright.chromium.launch(
            headless=args.headless,
            slow_mo=args.slow_mo_ms
        )
        
        # Create a new page
        page = browser.new_page()
        page.set_default_timeout(args.timeout_ms)
        
        # Navigate to the URL
        print(f"Navigating to: {args.url}")
        page.goto(args.url, wait_until="domcontentloaded")
        
        # Wait for page to be ready
        page.wait_for_load_state("networkidle")
        
        # Find the file input element and upload sample.png
        print(f"Uploading file: {sample_path}")
        file_input = page.query_selector('input[type="file"]')
        if file_input:
            file_input.set_input_files(str(sample_path))
        else:
            # Try to find file input with different selectors
            file_input = page.locator('input[type="file"]').first
            file_input.set_input_files(str(sample_path))
        
        # Wait a moment for upload to process
        time.sleep(1)
        
        # Poll for preview detection
        print("Checking for preview...")
        preview_detected = check_preview_appeared(page, min(args.timeout_ms, 30000))
        
        # Determine status and screenshot filename
        if preview_detected:
            status = "PASS"
            screenshot_path = results_dir / "preview_pass.png"
        else:
            status = "FAIL"
            screenshot_path = results_dir / "preview_fail.png"
        
        # Take full-page screenshot
        page.screenshot(path=str(screenshot_path), full_page=True)
        print(f"Screenshot saved: {screenshot_path}")
        
    except Exception as e:
        print(f"Error during test: {e}")
        status = "ERROR"
        screenshot_path = results_dir / "preview_fail.png"
        if browser:
            try:
                page = browser.contexts[0].pages[0] if browser.contexts else None
                if page:
                    page.screenshot(path=str(screenshot_path), full_page=True)
            except:
                pass
    
    finally:
        # Always close browser
        if browser:
            browser.close()
        if playwright:
            playwright.stop()
    
    # Write results to CSV
    write_result_to_csv(
        csv_path=str(csv_path),
        file_type="PNG",
        file_path=str(sample_path),
        preview_detected=preview_detected,
        status=status,
        screenshot=str(screenshot_path)
    )
    
    # Print summary
    print_summary(sample_path, preview_detected, status, screenshot_path)
    print(f"CSV             : {csv_path}")


if __name__ == "__main__":
    main()
