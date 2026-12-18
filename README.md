# GREENHOUSEJOBFINDER(1)

## NAME

GreenhouseJobFinder — Discover recent Greenhouse job postings through registered employer boards and manually collected Google search results.

## SYNOPSIS

**Working directory:** the GreenhouseJobFinder project directory (the directory containing `google_job_finder.py`).

Linux and macOS:

```bash
python3 google_job_finder.py
```

Windows (PowerShell or Command Prompt):

```powershell
py google_job_finder.py
```

On Windows, `python google_job_finder.py` is also an option if `python` is configured to launch a compatible interpreter.

## DESCRIPTION

GreenhouseJobFinder is a Python-based job discovery program that retrieves employment opportunities using the public Greenhouse Job Board API.

The program supports two complementary discovery methods:

- Direct retrieval of postings from registered employers.
- Extraction of job references from Google search results saved as HTML files.

Unregistered employers discovered through Google are displayed for manual review. The program does not automatically register them or query their entire job boards. Individual Google-discovered postings remain eligible for processing unless excluded.

Once employers have been registered, the program can operate without Google search results.

The program filters postings according to publication dates, update dates, geographic location, optional remote job inclusion, application history, and previously displayed results.

Qualifying postings are displayed in the terminal and saved to a timestamped report.

The program does not evaluate employment qualifications, perform Google searches automatically, or submit applications.

## INSTALLATION

### Requirements

- Python 3.12 or later recommended (tested with Python 3.12.3 on Ubuntu 24.04.3 LTS).
- An internet connection.
- No third-party Python packages or API keys are required.

Download or clone this repository from GitHub. If downloading as a ZIP, extract the repository archive into a directory of your choice. Keep the included Census Gazetteer ZIP file intact.

The program is expected to work on Linux, macOS, and Windows because it uses the Python standard library and platform-independent filesystem paths. Runtime testing has been performed only on Ubuntu; Windows and macOS compatibility has not been verified.

If using Google HTML discovery, create a folder named `search_results` inside the project directory using your file manager, or run the appropriate command from that directory.

Linux and macOS:

```bash
mkdir -p search_results
```

Windows (PowerShell or Command Prompt, if the folder does not already exist):

```powershell
mkdir search_results
```

The program uses only the Python standard library. No virtual environment, pip installation, or requirements.txt file is required. Users may optionally run the program with a compatible Python interpreter inside a virtual environment.

### First run

1. Review the configuration in `google_job_finder.py`. The supplied defaults use Columbus, Ohio, a 40-mile radius, and remote job inclusion.
2. For a different U.S. search area, change `TARGET_CITY`, `TARGET_STATE`, and `RADIUS_MILES`. For international searches or searches without geographic restrictions, set `GEO_FILTER_ENABLED = False`.
3. Create `employers.txt` with one desired Greenhouse board identifier per line (see EMPLOYER REGISTRATION), or save Google search result HTML files in `search_results/`. At least one of these discovery inputs is needed to find jobs.
4. Run the command for your operating system shown in SYNOPSIS from the project directory.

The personal tracking files are not distributed with the repository. Missing tracking files are treated as empty. Create application and employer exclusion files as needed; the program creates seen-job records and report files when qualifying results are saved.

## DIRECTORY STRUCTURE

```
GreenhouseJobFinder/
├── search_results/
├── job_reports/
├── 2026_Gaz_place_national.zip
├── applied_jobs.txt
├── employers.txt
├── excluded_employers.txt
├── seen_jobs.txt
├── geography.py
├── google_job_finder.py
├── .gitignore
├── LICENSE
└── README.md
```

| File or directory | Purpose |
|---|---|
| `search_results/` | Saved Google search result HTML files |
| `job_reports/` | Timestamped reports containing qualifying postings |
| `2026_Gaz_place_national.zip` | U.S. Census geographic reference data |
| `applied_jobs.txt` | Previously submitted applications |
| `employers.txt` | Manually curated Greenhouse employer boards |
| `excluded_employers.txt` | Employer boards excluded from searches |
| `seen_jobs.txt` | Previously displayed job postings |
| `geography.py` | Geographic parsing and distance calculations |
| `google_job_finder.py` | Main Python program |
| `.gitignore` | Excludes local records and generated files from Git |
| `LICENSE` | MIT software license |
| `README.md` | Program documentation |

The tree shows a typical working installation, including local files that are not distributed with the repository. The report directory is automatically created when needed.

## OPERATING INSTRUCTIONS

### Step 1 — Search Google (optional)

Perform Google searches using appropriate search expressions.

Examples:

```
site:job-boards.greenhouse.io ("Ohio" OR "OH")
```

```
site:job-boards.greenhouse.io ("Columbus, Ohio" OR "Columbus, OH")
```

```
site:job-boards.greenhouse.io ("0-2 years" OR "0-1 years" OR "no experience required") ("Columbus, Ohio" OR "Columbus, OH")
```

```
site:job-boards.greenhouse.io "0-2 years"
```

```
site:job-boards.greenhouse.io "no experience required"
```

Remote job discovery example:

```
site:job-boards.greenhouse.io "remote"
```

Additional search expressions may be used without modifying the program.

Google searches primarily serve to discover new employers and postings.

Experience-related search expressions are optional and do not impose experience requirements on the program's results.

### Step 2 — Save search results (optional)

For each Google search:

1. Display the page source in the browser.
2. Save the page source as an HTML file.
3. Place the file in `search_results/`.

Filenames do not matter, provided they end in `.html`.

Multiple search result files may be collected before running the program.

This step may be skipped when searching previously registered employers.

### Step 3 — Run the program

**Working directory:** the GreenhouseJobFinder project directory (the directory containing `google_job_finder.py`).

Linux and macOS:

```bash
python3 google_job_finder.py
```

Windows (PowerShell or Command Prompt):

```powershell
py google_job_finder.py
```

On Windows, `python google_job_finder.py` is also an option if `python` is configured to launch a compatible interpreter.

The program automatically:

1. Loads geographic reference data when geographic filtering is enabled.
2. Loads registered employers and employer exclusions.
3. Loads application history and previously seen job records.
4. Processes available Google HTML files.
5. Displays unregistered employers discovered through Google without registering them.
6. Retrieves postings from registered employers.
7. Combines postings from both discovery methods.
8. Removes duplicate and previously applied postings.
9. Suppresses previously seen postings when configured to do so.
10. Applies geographic and date filters.
11. Displays and saves qualifying postings.
12. Updates previously seen job records.
13. Displays a search summary.

An empty `search_results/` directory is permitted.

### Step 4 — Review the results

Qualifying postings appear in the terminal and in a timestamped report.

Each listing includes information such as:

- Job title.
- Employer.
- Location.
- Geographic distance or a remote designation, when geographic filtering is enabled.
- Numeric job ID.
- Composite job key.
- Original publication timestamp.
- Publication age.
- Last update timestamp.
- Update age.
- Job posting URL.

Review the qualifications, salary, location, and other employment requirements before deciding whether to apply.

### Step 5 — Record submitted applications

After successfully submitting an application:

Open `applied_jobs.txt` in any plain-text editor (create the file if it does not exist).

Copy the complete value displayed on the posting's `Job key:` line into the file.

Example:

```
standard:moac:5418993008
```

Record one job key per line.

Do not include the `Job key:` label.

Do not record applications that have not actually been submitted.

Future executions automatically suppress recorded applications, regardless of the previously seen configuration.

### Step 6 — Prepare for the next search

Old HTML files may be deleted when no longer needed.

Reports may be deleted after their contents have been reviewed.

The program does not automatically delete HTML files or reports.

Preserve the following persistent files:

- `employers.txt`
- `excluded_employers.txt`
- `applied_jobs.txt`
- `seen_jobs.txt`

These files allow the program to retain information between executions.

## EMPLOYER REGISTRATION

The `employers.txt` file contains registered Greenhouse employer board identifiers.

Example:

```
anthropic
bevicareers
pathrobotics
```

Employers are registered manually by the user. To add or remove board identifiers:

Open `employers.txt` in any plain-text editor (create the file if it does not exist).

Enter one board identifier per line. Blank lines and lines beginning with `#` are ignored. The program does not modify this file.

The identifier is the employer board token appearing in its Greenhouse URL, not necessarily the employer's official business name.

For example:

```
https://job-boards.greenhouse.io/anthropic
```

The corresponding board identifier is:

```
anthropic
```

European Greenhouse boards use the following registration format:

```
eu:examplecompany
```

Each registered, non-excluded employer is queried during each execution.

Unregistered, non-excluded employers discovered through Google are listed in the terminal. Their individual Google-discovered postings are processed, but their entire boards are not queried unless the user manually registers them before a subsequent execution. Unregistered employers may appear in the discovery list repeatedly.

## EMPLOYER EXCLUSION

The `excluded_employers.txt` file contains employer board identifiers that should not be searched.

Example:

```
cribl
```

To exclude an employer:

Open `excluded_employers.txt` in any plain-text editor (create the file if it does not exist).

Add its board identifier on a separate line.

Employer exclusions take precedence over employer registrations.

An excluded employer:

- Is not queried through direct employer retrieval.
- Is not displayed in the unregistered employer discovery list.
- Has its Google-discovered postings excluded.

An employer may remain in `employers.txt` while also appearing in `excluded_employers.txt`.

Removing an employer from `employers.txt` stops direct board retrieval but does not prevent its individual postings from being discovered through Google. Use `excluded_employers.txt` to suppress both discovery methods.

## SUPPORTED URL FORMATS

| Format | Domain |
|---|---|
| Standard | `job-boards.greenhouse.io` |
| European | `job-boards.eu.greenhouse.io` |
| Legacy | `boards.greenhouse.io` |

The European domain does not necessarily indicate that a job is located in Europe.

Geographic eligibility is determined separately from the Greenhouse hosting region.

## COMPOSITE JOB IDENTIFIERS

Versions 2.0 and 2.1 identify postings using three components:

```
region:employer:job_id
```

Examples:

```
standard:moac:5418993008
eu:examplecompany:1234567890
```

Composite identifiers distinguish postings by hosting region, employer board, and numeric job ID.

Both `applied_jobs.txt` and `seen_jobs.txt` use this format.

Numeric-only Version 1.0 identifiers are not supported by the current tracking files.

## CONFIGURATION

Configuration settings are located in `google_job_finder.py`.

To modify them:

Open `google_job_finder.py` in any plain-text editor.

### Default configuration

```
MAX_AGE_DAYS = 14

SHOW_PREVIOUSLY_SEEN = False

GEO_FILTER_ENABLED = True
INCLUDE_REMOTE_JOBS = True

TARGET_CITY = "Columbus"
TARGET_STATE = "OH"
RADIUS_MILES = 40
```

| Setting | Purpose |
|---|---|
| `MAX_AGE_DAYS` | Maximum age of qualifying publication or update |
| `SHOW_PREVIOUSLY_SEEN` | Controls whether previously displayed postings may reappear |
| `GEO_FILTER_ENABLED` | Enables or disables geographic filtering |
| `INCLUDE_REMOTE_JOBS` | Allows locations containing the word remote to bypass the geographic radius filter |
| `TARGET_CITY` | Geographic search origin city |
| `TARGET_STATE` | Geographic search origin state |
| `RADIUS_MILES` | Maximum straight-line distance from the search origin |

Changes take effect during the next execution.

## DATE FILTERING

The program retrieves two timestamps from the Greenhouse API:

- `first_published`
- `updated_at`

A posting qualifies under the date filter if either usable timestamp falls within the configured age interval.

The default interval is 14 days.

Postings are classified as:

| Classification | Meaning |
|---|---|
| Newly published | Original publication falls within the configured interval |
| Recently updated | Update falls within the interval, but original publication does not qualify as recent |
| Older | Both usable dates fall outside the interval |
| Unknown date status | Available timestamps do not permit a reliable date classification |

Newly published status takes precedence over recently updated status.

The program uses a rolling time interval rather than calendar dates.

Future timestamps are not accepted as evidence of recent publication or updating.

A recently updated posting is not necessarily a newly created employment opportunity.

## GEOGRAPHIC FILTERING

Job discovery can be used internationally. Geographic radius filtering is currently limited to recognizable U.S. locations, with the optional remote exception described below. Users outside the United States can disable geographic filtering.

Geographic filtering uses the U.S. Census Gazetteer data contained in:

```
2026_Gaz_place_national.zip
```

The program reads the geographic reference data directly from the ZIP archive.

Manual extraction is unnecessary. The archive is included in the repository and is not required when geographic filtering is disabled.

The default geographic search area is a 40-mile radius centered on Columbus, Ohio.

The program uses geographic coordinates and the Haversine formula to calculate straight-line distances.

These distances are not driving distances or estimates of commuting time.

### Multiple locations

When a posting contains multiple recognizable locations, the program calculates the distance to each resolvable location.

The shortest distance determines geographic eligibility.

A posting qualifies if at least one recognized location falls within the configured radius.

### Unknown locations

When geographic filtering is enabled, postings without a resolvable U.S. location are excluded unless they qualify under the remote job exception. Foreign locations and unparseable location descriptions are otherwise excluded.

A posting containing a valid local location may qualify even when additional locations cannot be resolved.

### Remote jobs

The default setting is:

```
INCLUDE_REMOTE_JOBS = True
```

When geographic filtering is enabled, a location containing the standalone word `remote` (case-insensitive) bypasses the geographic radius requirement. This applies to both preliminary employer-list filtering and final job-detail filtering.

Remote postings remain subject to the date, employer exclusion, application history, and previously seen filters.

Remote listings display:

```
Distance: Not applicable - remote
```

The program does not determine whether a remote job is available to applicants in a particular state or country. Remote postings with geographic restrictions, including foreign remote postings, may be included. The applicant must review the actual posting. The word-based detection may also match labels such as `non-remote` or `not remote`; it does not interpret the meaning of the location text.

To disable the remote exception, set:

```
INCLUDE_REMOTE_JOBS = False
```

Postings then must satisfy the ordinary geographic filter. A posting with both remote and a recognizable local location may still qualify through that local location.

### Changing the search area

Modify the target city, state, and radius in `google_job_finder.py`.

For example:

```
TARGET_CITY = "Chicago"
TARGET_STATE = "IL"
RADIUS_MILES = 40
```

The target city and state must exist in the geographic reference data.

### Disabling geographic filtering

Set:

```
GEO_FILTER_ENABLED = False
```

This disables geographic restrictions, including restrictions on foreign and unknown locations.

It does not establish a nationwide U.S.-only filter. The remote inclusion switch does not restrict results when geographic filtering is disabled.

## API REQUEST OPTIMIZATION

Direct employer retrieval provides preliminary location information for many postings.

When geographic filtering is enabled, the program uses this information to eliminate geographically ineligible postings before requesting individual job details. When remote inclusion is enabled, preliminary locations containing the word remote bypass this exclusion.

Previously applied and previously seen postings are also suppressed before individual detail requests.

This significantly reduces network traffic and execution time.

During Version 2.0 integration testing, a run containing 7,422 unique postings required only 67 individual job-detail requests after geographic filtering and previously seen suppression.

## DUPLICATE HANDLING

The program removes duplicate postings discovered:

- Within individual Google HTML files.
- Across multiple Google HTML files.
- Through both Google discovery and direct employer retrieval.

Duplicate detection uses composite job identifiers.

If an employer republishes a position using a different job ID, the program treats it as a distinct posting.

Duplicate handling does not compare job titles or descriptions.

## APPLICATION HISTORY

The `applied_jobs.txt` file contains composite job keys corresponding to previously submitted applications.

Application history is maintained manually.

Previously applied postings are always excluded.

Application history takes precedence over previously seen history.

## PREVIOUSLY SEEN HISTORY

The `seen_jobs.txt` file is maintained automatically.

A posting is recorded after qualifying for display and being successfully saved to a report.

The program does not record postings merely because they were retrieved or examined.

Older postings and geographically excluded postings are not recorded as seen.

Consequently, these postings may be evaluated again during subsequent executions.

Previously seen records do not automatically expire.

### Normal operating mode

```
SHOW_PREVIOUSLY_SEEN = False
```

Previously displayed postings are suppressed.

This prevents the same qualifying postings from appearing repeatedly during daily searches.

### Review mode

```
SHOW_PREVIOUSLY_SEEN = True
```

Previously displayed postings may appear again if they satisfy the current date and geographic filters.

Previously applied postings remain excluded.

Existing seen records are not duplicated.

Review mode is useful when recovering previously displayed opportunities or changing geographic search settings.

## JOB REPORTS

Qualifying postings are automatically saved in:

```
job_reports/
```

Report filenames use the following format:

```
YYYYMMDD-HHMMSS-microseconds.txt
```

Example:

```
job_reports/20261216-230949-116698.txt
```

Timestamps use the computer's local time.

Each report contains the qualifying job listings displayed during that execution.

Reports do not contain the entire terminal session or search summary.

Listings are written incrementally rather than waiting until the execution finishes.

This permits previously saved results to remain available if the program is interrupted.

No report is created when no qualifying postings are found.

Reports may be reviewed after the program has finished or after the computer has been restarted.

Deleting a report does not remove its corresponding previously seen records.

## SEARCH SUMMARY

At the end of each completed execution, the program displays a statistical summary.

| Statistic | Meaning |
|---|---|
| HTML files processed | Number of Google HTML input files processed |
| Registered employers | Number of active, non-excluded employer boards |
| New employers discovered | Distinct unregistered, non-excluded employer boards discovered through Google during the execution |
| Employer jobs collected | Postings retrieved through direct employer queries |
| Employer API errors | Failed employer board retrievals |
| Excluded job URLs | Google-discovered references belonging to excluded employers |
| Total jobs collected | Combined collected job references |
| Duplicates removed | Duplicate references eliminated during combined discovery |
| Total unique jobs | Distinct, non-excluded postings collected |
| Previously applied | Postings suppressed by application history |
| Previously seen skipped | Postings suppressed by previously seen history |
| Newly published jobs | Qualifying recently published postings |
| Recently updated jobs | Qualifying recently updated postings |
| Total recent jobs | Total qualifying postings displayed |
| Both dates older than configured age | Postings classified as older |
| Unavailable jobs | Individual postings returning HTTP 404 |
| Unknown date status | Postings without a reliable date classification |
| Other errors | Other individual retrieval or processing failures |
| API requests avoided | Individual detail requests avoided through preliminary geographic filtering |
| Outside geographic radius | Postings excluded by final geographic distance checking |
| Unknown geographic location | Postings excluded by final geographic location checking |

The report filename is displayed when a report has been generated.

Preliminary geographic exclusions are counted under API requests avoided rather than the final geographic exclusion counters.

## NETWORK BEHAVIOR

The program requires an internet connection.

It uses the public Greenhouse Job Board API.

Direct employer queries retrieve available posting lists.

Individual job-detail queries retrieve additional posting information.

A one-second delay is included between network checks to reduce request frequency.

Employer API errors are reported without terminating the entire search.

A failed employer retrieval does not automatically remove or exclude that employer.

Temporary network failures may resolve during subsequent executions.

Automatic retry functionality is not currently implemented.

No API key, Greenhouse account, or paid subscription is required.

## SECURITY AND PRIVACY

The program does not:

- Access browser accounts, cookies, or passwords.
- Automatically submit employment applications.
- Upload résumés or personal information.
- Send messages to employers.
- Automatically perform Google searches.
- Modify or delete Google HTML input files.
- Automatically modify `employers.txt`.
- Require third-party Python packages.
- Use paid services.

The program sends public employer identifiers and job IDs to the Greenhouse API.

Employer registrations, application history, previously seen records, and reports are maintained locally.

## LIMITATIONS

- Entire employer boards are searched only when manually registered; individual postings may also be discovered through Google.
- The program does not search every Greenhouse employer automatically.
- The program does not evaluate professional experience, educational qualifications, or other employment requirements.
- Geographic filtering depends on recognizable location descriptions and available Census geographic data.
- Some valid local postings may be excluded because their location descriptions cannot be resolved.
- Preliminary location filtering may exclude postings whose detailed location information differs from their employer-list information.
- Remote detection relies on the location field containing the standalone word remote; postings advertised as remote only in their descriptions may be missed.
- Remote geographic restrictions and eligibility are not evaluated. Word-based detection may include misleading location labels.
- Geographic distances do not represent road distances.
- A recent publication or update does not guarantee that applications remain open.
- Different job IDs may represent substantially identical employment opportunities.
- Temporary employer API failures may result in incomplete search coverage.
- European URL handling is supported in the implementation but has not received the same live integration testing as standard U.S. boards.
- Version 1.0 application records are not automatically migrated.
- The program must be executed from the project directory because it uses relative file paths.

## TROUBLESHOOTING

| Problem | Solution |
|---|---|
| No HTML files found | No action is required when searching registered employers |
| No registered employers | Collect Google HTML files for individual postings or manually register employer boards for direct retrieval |
| No recent jobs found | Review date, geographic, and previously seen settings |
| No report generated | No qualifying postings were found |
| Previously displayed jobs are missing | Set `SHOW_PREVIOUSLY_SEEN = True` if review is desired |
| Previously applied job appears | Verify its complete composite job key in `applied_jobs.txt` |
| Employer repeatedly returns HTTP 404 | Verify its board identifier or add it to the exclusion file |
| Employer API timeout | Try again during a subsequent execution |
| Individual job unavailable | The posting may have been removed |
| Geographic origin not found | Verify the configured city and state |
| Geographic reference data missing | Restore the Census Gazetteer ZIP archive |
| Unexpected geographic exclusions | Review the location description and geographic configuration |
| Remote postings missing | Verify `INCLUDE_REMOTE_JOBS` and whether the location field contains the word remote |
| Discovered employer not searched directly | Manually add its board identifier to `employers.txt` if desired |
| Invalid job key | Verify the region, employer identifier, and numeric job ID |
| Incorrect working directory | Execute from the directory containing `google_job_finder.py` |

## DAILY OPERATING PROCEDURE

For routine searches:

1. Optionally collect new Google search results.
2. Execute the program.
3. Review the search summary for retrieval errors.
4. Review unregistered employers displayed in the terminal and manually register any desired boards.
5. Review newly generated job reports, including geographic eligibility for remote postings.
6. Submit applications manually.
7. Record successfully submitted applications.
8. Delete reviewed reports and obsolete HTML files when desired.

Maintain normal operating mode:

```
SHOW_PREVIOUSLY_SEEN = False
GEO_FILTER_ENABLED = True
INCLUDE_REMOTE_JOBS = True
```

Adjust geographic filtering and remote inclusion as appropriate for your search area.

Registered employers remain available for future searches even after their original Google HTML files have been deleted.

## COST

| Component | Additional cost |
|---|---:|
| Python | $0.00 |
| Google searches | $0.00 |
| Greenhouse public API | $0.00 |
| U.S. Census geographic data | $0.00 |
| Additional Python packages | $0.00 |
| Software development expenditure | $0.00 |
| **Total additional monetary expenditure** | **$0.00** |

## VERSION

Version 2.1

Release date: December 17, 2026.

### Version 1.0 — December 6, 2026

- Google HTML job discovery.
- Individual Greenhouse API retrieval.
- Publication date filtering.
- Numeric application history.
- Duplicate removal.

### Version 2.0 — December 16, 2026

- Persistent employer registration.
- Automatic employer discovery.
- Direct employer board retrieval.
- Operation without Google HTML files.
- Employer exclusions.
- Publication and update date filtering.
- Geographic radius filtering.
- Multiple-location handling.
- Preliminary geographic API request optimization.
- Composite job identifiers.
- Persistent previously seen history.
- Configurable previously seen suppression.
- Automatic timestamped job reports.
- Incremental report writing.
- Expanded search statistics.
- Combined Google and employer discovery.

### Version 2.1 — December 17, 2026

- Manual employer registration replaces automatic registration.
- Terminal display of unregistered employers discovered through Google.
- Configurable remote job inclusion.
- Remote exceptions in preliminary and final geographic filtering.
- Remote distance designation in terminal listings and reports.

## AUTHORS

Wayne Lubin — Project Owner

ChatGPT — Software Development and Technical Documentation

## LICENSE AND DATA ATTRIBUTION

The software and associated documentation are distributed under the MIT License. See `LICENSE` for the full terms. The license applies to rights held in the software and documentation.

The included `2026_Gaz_place_national.zip` is U.S. Census Bureau geographic reference data, distributed separately from the software under its original public-domain status. Source: [U.S. Census Bureau — Gazetteer Files](https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.html).

GreenhouseJobFinder is an independent project and is not affiliated with or endorsed by Greenhouse, Google, or the U.S. Census Bureau.

## BUGS

Core functionality has passed controlled runtime and integration testing. Version 2.1 testing verified unchanged employer-file checksums and successful execution with remote inclusion enabled and disabled.

Temporary external API failures remain possible.

Comprehensive testing across every Greenhouse employer, hosting region, and location format has not been conducted. Runtime testing was performed on Ubuntu 24.04.3 LTS with Python 3.12.3; Windows and macOS have not been tested.

## SEE ALSO

- [Greenhouse Job Board API documentation](https://docs.greenhouse.io/job-board)
- [U.S. Census Gazetteer Files](https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.html)
- [Google Search](https://www.google.com)
