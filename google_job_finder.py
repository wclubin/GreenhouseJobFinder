import re
import json
import time
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError
from datetime import datetime, timezone, timedelta
from geography import (
    load_places,
    get_coordinates,
    minimum_distance
)

MAX_AGE_DAYS = 14
SHOW_PREVIOUSLY_SEEN = False

GEO_FILTER_ENABLED = True
INCLUDE_REMOTE_JOBS = True
TARGET_CITY = "Columbus"
TARGET_STATE = "OH"
RADIUS_MILES = 40

INPUT_DIR = Path("search_results")
REPORT_DIR = Path("job_reports")
APPLIED_FILE = Path("applied_jobs.txt")
SEEN_FILE = Path("seen_jobs.txt")
EMPLOYERS_FILE = Path("employers.txt")
EXCLUDED_EMPLOYERS_FILE = Path("excluded_employers.txt")


if GEO_FILTER_ENABLED:
    places = load_places()

    origin = get_coordinates(
        places, TARGET_CITY, TARGET_STATE
    )

    if origin is None:
        raise SystemExit("Target city/state not found.")

    print(
        f"Geographic filter: {TARGET_CITY}, "
        f"{TARGET_STATE}, {RADIUS_MILES}-mile radius"
    )
else:
    print("Geographic filter: Disabled")


def is_remote(location):
    return (
        isinstance(location, str)
        and re.search(r"\bremote\b", location, re.I) is not None
    )


def parse_date(value):
    if not value:
        return None

    try:
        date = datetime.fromisoformat(value)

        if date.tzinfo is None:
            return None

        return date

    except (ValueError, TypeError):
        return None


# Load composite job keys.

def load_job_keys(file_path):
    if not file_path.exists():
        return set()

    keys = set()
    for number, line in enumerate(
        file_path.read_text(encoding="utf-8").splitlines(), start=1
    ):
        if not line.strip():
            continue
        parts = line.strip().lower().split(":")
        if (len(parts) != 3 or parts[0] not in ("standard", "eu")
                or not parts[1] or not parts[2].isdigit()):
            raise SystemExit(f"Invalid job key in {file_path}, line {number}: {line}")
        keys.add(tuple(parts))
    return keys


applied_keys = load_job_keys(APPLIED_FILE)
seen_keys = load_job_keys(SEEN_FILE)

print(f"Previously recorded applications: {len(applied_keys)}")
print(f"Previously seen jobs: {len(seen_keys)}")
print(f"Show previously seen jobs: {SHOW_PREVIOUSLY_SEEN}")

# Load employer lists.

def load_employers(file_path):
    if not file_path.exists():
        return set()

    return {
        line.strip().lower()
        for line in file_path.read_text(
            encoding="utf-8"
        ).splitlines()
        if line.strip() and not line.strip().startswith("#")
    }


employers = load_employers(EMPLOYERS_FILE)
excluded_employers = load_employers(EXCLUDED_EMPLOYERS_FILE)

employers -= excluded_employers

print(f"Registered employers: {len(employers)}")
print(f"Excluded employers: {len(excluded_employers)}")

# Recognize standard, European, and legacy Greenhouse URLs.

pattern = (
    r"https?://"
    r"(job-boards\.greenhouse\.io|"
    r"job-boards\.eu\.greenhouse\.io|"
    r"boards\.greenhouse\.io)"
    r"/([\w.-]+)/jobs/(\d+)"
)

# Find all input HTML files.

html_files = sorted(INPUT_DIR.glob("*.html"))

if not html_files:
    print("No HTML files found in search_results.")

print(f"Found {len(html_files)} HTML files.\n")

jobs = {}
total_collected = 0
new_employers = set()
excluded_jobs = 0

for html_file in html_files:

    html = html_file.read_text(encoding="utf-8")

    matches = list(dict.fromkeys(re.findall(pattern, html)))

    print(f"{html_file.name}: {len(matches)} unique URLs")

    total_collected += len(matches)

    for domain, board, job_id in matches:

        region = "eu" if ".eu." in domain else "standard"

        board = board.lower()
        employer = board

        if region == "eu":
            employer = f"eu:{employer}"

        if employer in excluded_employers:
            excluded_jobs += 1
            continue

        if employer not in employers:
            new_employers.add(employer)

        key = (region, board, job_id)

        if key not in jobs:
            jobs[key] = (domain, board, job_id)


# Display unregistered employers discovered through Google.

if new_employers:

    print("\nUnregistered employers discovered:")

    for employer in sorted(new_employers):
        print(f"  {employer}")


print(f"\nNew employers discovered: {len(new_employers)}")
print(f"Total registered employers: {len(employers)}")
print(f"Excluded jobs: {excluded_jobs}")

# Retrieve jobs directly from registered employers.

employer_jobs_collected = 0
employer_api_errors = 0
employer_job_cache = {}

print("\nSearching registered employers...\n")

for employer in sorted(employers):

    if employer.startswith("eu:"):
        region = "eu"
        board = employer[3:]
        domain = "job-boards.eu.greenhouse.io"
        api_domain = "boards-api.eu.greenhouse.io"
    else:
        region = "standard"
        board = employer
        domain = "job-boards.greenhouse.io"
        api_domain = "boards-api.greenhouse.io"

    api_url = (
        f"https://{api_domain}/v1/boards/"
        f"{board}/jobs"
    )

    try:
        with urlopen(api_url, timeout=15) as response:
            data = json.load(response)

        employer_jobs = data["jobs"]

        print(f"{employer}: {len(employer_jobs)} jobs")

        for job in employer_jobs:

            job_id = str(job["id"])

            employer_jobs_collected += 1
            total_collected += 1

            key = (region, board, job_id)
            employer_job_cache[key] = job

            if key not in jobs:
                jobs[key] = (domain, board, job_id)

    except Exception as error:
        employer_api_errors += 1
        print(f"{employer}: API error - {error}")

    time.sleep(1)

print(f"\nEmployer jobs collected: {employer_jobs_collected}")
print(f"Employer API errors: {employer_api_errors}")

duplicates = total_collected - excluded_jobs - len(jobs)

# Exclude previously applied and previously seen jobs.

pending_jobs = []
already_applied = 0
already_seen = 0

for key, job in jobs.items():
    if key in applied_keys:
        already_applied += 1
        continue
    if not SHOW_PREVIOUSLY_SEEN and key in seen_keys:
        already_seen += 1
        continue
    pending_jobs.append(job)

print(f"\nTotal jobs collected: {total_collected}")
print(f"Duplicates removed: {duplicates}")
print(f"Unique jobs: {len(jobs)}")
print(f"Previously applied: {already_applied}")
print(f"Previously seen skipped: {already_seen}")
print(f"Jobs to check: {len(pending_jobs)}\n")

# Establish date cutoff.

now = datetime.now(timezone.utc)
cutoff = now - timedelta(days=MAX_AGE_DAYS)

# Establish the job report filename.

report_timestamp = datetime.now().strftime(
    "%Y%m%d-%H%M%S-%f"
)

report_file = REPORT_DIR / f"{report_timestamp}.txt"

newly_published = 0
recently_updated = 0
old = 0
unavailable = 0
unknown = 0
errors = 0
outside_radius = 0
unknown_location = 0
api_requests_avoided = 0


# Check each remaining job.

for index, (domain, board, job_id) in enumerate(
    pending_jobs, start=1
):

    region = "eu" if ".eu." in domain else "standard"
    key = (region, board, job_id)
    cached_job = employer_job_cache.get(key)


    # Skip geographically irrelevant jobs before requesting details.
    if GEO_FILTER_ENABLED and cached_job is not None:
        cached_location = (cached_job.get("location") or {}).get("name")

        if not (INCLUDE_REMOTE_JOBS and is_remote(cached_location)):

            distance = minimum_distance(
                places, origin, cached_location
            )

            if distance is None or distance > RADIUS_MILES:
                api_requests_avoided += 1
                continue

    url = f"https://{domain}/{board}/jobs/{job_id}"

    if ".eu." in domain:
        api_domain = "boards-api.eu.greenhouse.io"
    else:
        api_domain = "boards-api.greenhouse.io"

    api_url = (
        f"https://{api_domain}/v1/boards/"
        f"{board}/jobs/{job_id}"
    )

    print(f"Checking job {index} of {len(pending_jobs)}...")

    try:
        with urlopen(api_url, timeout=15) as response:
            job = json.load(response)

        published = job.get("first_published")
        updated = job.get("updated_at")

        published_date = parse_date(published)
        updated_date = parse_date(updated)

        published_recently = (
            published_date is not None
            and cutoff <= published_date <= now
        )

        updated_recently = (
            updated_date is not None
            and cutoff <= updated_date <= now
        )

        if published_recently or updated_recently:

            location = (job.get("location") or {}).get("name")
            distance = None

            remote_job = INCLUDE_REMOTE_JOBS and is_remote(location)

            if GEO_FILTER_ENABLED and not remote_job:

                distance = minimum_distance(
                    places, origin, location
                )

                if distance is None:
                    unknown_location += 1
                    time.sleep(1)
                    continue

                if distance > RADIUS_MILES:
                    outside_radius += 1
                    print(f"Excluded: {job.get('title')} | {location} | {distance:.2f} miles")
                    time.sleep(1)
                    continue

            job_status = (
                "NEWLY PUBLISHED JOB" if published_recently
                else "RECENTLY UPDATED JOB"
            )
            job_key = ":".join(key)
            report_lines = [
                job_status,
                f"Title: {job.get('title')}",
                f"Employer: {board}",
                f"Location: {location or 'Unknown'}"
            ]


            if GEO_FILTER_ENABLED:
                if remote_job:
                    report_lines.append("Distance: Not applicable - remote")
                elif distance is not None:
                    report_lines.append(f"Distance: {distance:.2f} miles")

            report_lines.extend([
                f"Job ID: {job_id}",
                f"Job key: {job_key}",
                f"First published: {published or 'Unknown'}"
            ])

            if published_date is not None and published_date <= now:
                report_lines.append(f"Publication age: {(now - published_date).days} days")
            else:
                report_lines.append("Publication age: Unknown")

            report_lines.append(f"Last updated: {updated or 'Unknown'}")

            if updated_date is not None and updated_date <= now:
                report_lines.append(f"Update age: {(now - updated_date).days} days")
            else:
                report_lines.append("Update age: Unknown")

            report_lines.extend([f"URL: {url}", "-" * 60])
            report_text = "\n".join(report_lines)

            # Save before marking the job as seen.
            REPORT_DIR.mkdir(exist_ok=True)
            with report_file.open("a", encoding="utf-8") as file:
                file.write(report_text + "\n\n")

            print("\n" + report_text)

            if published_recently:
                newly_published += 1
            else:
                recently_updated += 1

            if key not in seen_keys:
                with SEEN_FILE.open("a", encoding="utf-8") as file:
                    file.write(f"{job_key}\n")
                seen_keys.add(key)

        elif (
            published_date is not None
            and updated_date is not None
            and published_date < cutoff
            and updated_date < cutoff
        ):
            old += 1

        else:
            unknown += 1

    except HTTPError as error:
        if error.code == 404:
            unavailable += 1
        else:
            errors += 1
            print(f"Error: {error}")

    except Exception as error:
        errors += 1
        print(f"Error: {error}")

    time.sleep(1)

# Display final summary.

print("\n" + "=" * 60)
print("SEARCH SUMMARY")
print("=" * 60)
print(f"HTML files processed:     {len(html_files)}")
print(f"Registered employers:     {len(employers)}")
print(f"New employers discovered: {len(new_employers)}")
print(f"Employer jobs collected:  {employer_jobs_collected}")
print(f"Employer API errors:      {employer_api_errors}")
print(f"Excluded job URLs:        {excluded_jobs}")
print(f"Total jobs collected:     {total_collected}")
print(f"Duplicates removed:       {duplicates}")
print(f"Total unique jobs:        {len(jobs)}")
print(f"Previously applied:       {already_applied}")
print(f"Previously seen skipped:  {already_seen}")
print(f"Newly published jobs:     {newly_published}")
print(f"Recently updated jobs:    {recently_updated}")
print(f"Total recent jobs:        {newly_published + recently_updated}")
print(f"Both dates older than {MAX_AGE_DAYS} days: {old}")
print(f"Unavailable jobs:         {unavailable}")
print(f"Unknown date status:      {unknown}")
print(f"Other errors:             {errors}")
print(f"API requests avoided:     {api_requests_avoided}")

if GEO_FILTER_ENABLED:
    print(f"Outside geographic radius: {outside_radius}")
    print(f"Unknown geographic location: {unknown_location}")

if report_file.exists():
    print(f"\nJob report saved to: {report_file}")
else:
    print("\nNo job report generated.")
