import json
import argparse
from urllib.parse import urlparse
from datetime import datetime
from pathlib import Path
import os
import zoneinfo

def get_local_time():
    """Get the current local time, using the TZ environment variable if set.

    Returns:
        datetime: Localized current datetime object.
    """
    # Try to get the timezone from the environment variable
    tz_name = os.environ.get("TZ")
    try:
        tz = zoneinfo.ZoneInfo(tz_name) if tz_name else None
    except zoneinfo.ZoneInfoNotFoundError:
        tz = None
    # Return the current time in the detected timezone, or system local time
    return datetime.now(tz).astimezone()

def load_har(har_path):
    """Load a HAR file from disk and parse its JSON content.

    Args:
        har_path (str): Path to the HAR file.

    Returns:
        dict: Parsed HAR file as a Python dictionary.
    """
    # Open the HAR file and load its contents as JSON
    with open(har_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def extract_requests(har_data):
    """Extract the list of HTTP request entries from HAR data.

    Args:
        har_data (dict): Parsed HAR file data.

    Returns:
        list: List of request entries from the HAR file.

    Raises:
        ValueError: If the HAR file does not contain expected structure.
    """
    # Attempt to retrieve the entries containing HTTP requests
    try:
        return har_data['log']['entries']
    except KeyError:
        raise ValueError("Invalid HAR format: missing 'log.entries'")

def filter_requests_by_keywords(entries, keywords):
    """Filter HAR request entries by matching keywords in the domain.

    Args:
        entries (list): List of HAR request entries.
        keywords (list): List of keyword strings to filter domains by.

    Returns:
        dict: Dictionary mapping each keyword to a list of matched requests.
    """
    # Initialize results dictionary for each keyword
    results = {k: [] for k in keywords}

    # Iterate through each entry and check if any keyword matches the domain
    for entry in entries:
        request = entry.get('request', {})
        url = request.get('url', '')
        parsed = urlparse(url)

        for keyword in keywords:
            # If the keyword is found in the request's netloc, add to results
            if keyword in parsed.netloc:
                results[keyword].append({
                    'method': request.get('method'),
                    'url': url,
                    'status': entry.get('response', {}).get('status'),
                    'domain': parsed.netloc
                })

    return results

def save_results_to_log(results, har_filename, output_dir):
    """Save filtered HAR request results to a log file, with local time.

    Args:
        results (dict): Dictionary of keyword to matched requests.
        har_filename (str): Original HAR file name.
        output_dir (str or Path): Directory to save the log file.

    Returns:
        Path: Path object pointing to the created log file.
    """
    # Get the current local time for timestamping the log
    now = get_local_time()
    timestamp = now.strftime('%Y%m%d_%H%M%S')
    base_name = Path(har_filename).stem
    log_filename = f"{base_name}_log_{timestamp}.txt"
    log_path = Path(output_dir) / log_filename

    # Write results to the log file in a readable format
    with open(log_path, 'w', encoding='utf-8') as f:
        f.write(f"=== HAR Analysis Log ===\nGenerated: {now.strftime('%Y-%m-%d %H:%M:%S %Z')}\n\n")
        for keyword, matches in results.items():
            f.write(f"## Keyword: '{keyword}' ({len(matches)} matches)\n")
            if matches:
                for i, m in enumerate(matches, 1):
                    f.write(f"{i}. [{m['status']}] {m['method']} {m['url']}\n")
            else:
                f.write("No matches found.\n")
            f.write("\n")

    return log_path

def main():
    """Main entry point for the HAR keyword analyzer script.

    Parses command-line arguments, loads the HAR file, filters requests by keyword,
    writes results to a log file, and prints the log location.
    """
    # Set up argument parser for command-line usage
    parser = argparse.ArgumentParser(description="Filter HAR requests by keyword in domain and save results to a log.")
    parser.add_argument("har_file", help="Path to the HAR file")
    parser.add_argument("keywords", nargs="+", help="Keywords to filter domains by (e.g., google cdn)")
    args = parser.parse_args()

    # Load HAR data and extract request entries
    har_data = load_har(args.har_file)
    entries = extract_requests(har_data)
    # Filter requests by provided keywords
    results = filter_requests_by_keywords(entries, args.keywords)

    # Save results to a log file and print its location
    output_log = save_results_to_log(results, args.har_file, "/usr/app/storage")
    print(f"\nLog written to: {output_log.resolve()}\n")

if __name__ == "__main__":
    # Run the main function if this script is executed directly
    main()
