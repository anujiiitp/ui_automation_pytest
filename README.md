# OrangeHRM UI Automation Framework

This Selenium and Pytest project automates read-only and authentication flows on the OrangeHRM live demo at `https://opensource-demo.orangehrmlive.com/`. Page objects keep login and dashboard interactions separate from the test cases. The framework also provides browser selection, per-test logging, failure screenshots, screen recordings, and an HTML report.

## Requirements and installation

- Python 3
- Chrome, Firefox, or Edge

Install dependencies from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install -r requirements.txt
```

The demo URL and credentials are configured in `Configurations/config.ini`:

```ini
[common info]
baseURL = https://opensource-demo.orangehrmlive.com/
username = Admin
password = admin123
```

## Running tests

Run tests from `testCases` so the configured HTML report path resolves correctly:

```powershell
cd testCases
pytest
```

Run a specific test file or choose another browser:

```powershell
pytest test_login.py
pytest test_home_page_test_cases.py
pytest test_login.py --browser=firefox
```

For separate pytest invocations (including a PowerShell loop over matching files), results accumulate in the same `Reports/report.html`:

```powershell
$testFiles = Get-ChildItem .\testCases\test_*.py
$firstRun = $true
$testFiles | ForEach-Object {
    if ($firstRun) { pytest $_.FullName --reset-html-report }
    else { pytest $_.FullName }
    $firstRun = $false
}
```

Use `--reset-html-report` on the first invocation to start a fresh cumulative report; later invocations append to it. For one suite, pass the same flag to start fresh. A single invocation with multiple file paths also produces one report as usual.

Chrome is the default browser. Supported values for `--browser` are `chrome`, `firefox`, and `edge`.

## Covered scenarios

- Login page loads and displays the expected OrangeHRM title.
- Valid demo credentials open the dashboard.
- Invalid passwords and unknown users are rejected.
- Empty credentials show required-field validation.
- Dashboard is available after login and redirects to login when unauthenticated.
- Logout returns to the login page.
- PIM, Directory, Leave, and Time modules can be opened from the dashboard menu.

Authentication tests use the shared demo account. Tests avoid creating or editing demo records.

## Reports and artifacts

- `Reports/report.html`: self-contained Pytest HTML report, saved relative to the repository regardless of the current working directory. Results accumulate across invocations; use `--reset-html-report` to start fresh. Pass `--html=path/to/report.html` to choose another location.
- `Logs/<test-name>.log`: per-test logs.
- `tempdirectory/<test-name>.png`: screenshots captured on test failures.
- `Recordings/<test-name>.mp4`: screen recording for each test.

Disable video recording for a run with `--no-record-video`. Use `pytest -n 2` for parallel execution when the demo site and local machine can support concurrent browser sessions.

The `confluence-report-publisher` agent can upload `Reports/report.html` to a Confluence page. Configure `CONFLUENCE_EMAIL` and `CONFLUENCE_API_TOKEN` in the secure environment used by the agent's terminal; the uploader reads them at runtime and never accepts credentials as command-line arguments. The agent verifies the uploaded attachment before publishing its summary and link.

## Project structure

| Path | Description |
|---|---|
| `testCases/` | OrangeHRM tests and Pytest configuration |
| `pageObjects/` | Login and dashboard page objects |
| `Configurations/` | Demo URL and credentials |
| `utilities/` | Configuration, logging, spreadsheet, recording, and Confluence upload helpers |
| `Reports/`, `Logs/`, `Recordings/`, `tempdirectory/` | Generated test artifacts |
