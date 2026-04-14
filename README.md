# Instahyre Auto Apply Bot

Automate job applications on [Instahyre](https://www.instahyre.com/) using Selenium. The script clicks **"View »"** → **"Apply"** on every job listing, handles bulk apply modals, and auto-recovers from browser crashes.

## Features

- **One-click automation** — Applies to all available jobs on Instahyre automatically
- **Bulk apply handling** — Detects and clicks "Apply" on the "similar jobs" modal
- **Persistent login** — Uses a saved Chrome profile so you only log in once
- **Auto-recovery** — Restarts the browser if Chrome crashes mid-session
- **Pagination** — Automatically moves to the next page when all jobs on the current page are processed

## Prerequisites

- **Python 3.7+**
- **Google Chrome** installed
- **Selenium 4.6+** (auto-manages ChromeDriver)

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/DIPURAO/instahyre-auto-apply.git
   cd instahyre-auto-apply
   ```

2. Install dependencies:
   ```bash
   pip install selenium
   ```

## Usage

1. Run the script:
   ```bash
   python instahyre_auto_apply.py
   ```

2. Chrome will open with the Instahyre job listings page.

3. **First run only:** Log in to your Instahyre account in the browser. The script will auto-detect your login and start applying.

4. On subsequent runs, your login session is remembered (persistent Chrome profile).

5. The script will:
   - Click **"View »"** on each job card
   - Click **"Apply"** in the job detail modal
   - Handle any **bulk apply** popups for similar jobs
   - Move to the **next page** automatically
   - **Restart Chrome** if the browser crashes

## Configuration

Edit these variables in `instahyre_auto_apply.py` to customize:

```python
# Change the job search URL (skills, company size, job type)
URL = "https://www.instahyre.com/candidate/opportunities/?company_size=0&job_type=0&search=true&skills=.NET"
```

To search for different skills, change `skills=.NET` to your desired skill (e.g., `skills=Python`, `skills=React`).

## Disclaimer

This tool is for educational purposes. Use responsibly and in accordance with Instahyre's terms of service. The author is not responsible for any consequences of using this automation.

## License

MIT
