# Comprehensive Automation Suite

A modular, robust, and extendable automation suite written in Python. It includes a file organizer, web scraper, email automation module, system monitor, and task scheduler, bundled with a Tkinter GUI and a CLI.

## Features

1. **File Organizer**: Automatically categories files within a monitored directory. Handles duplicates by appending timestamps.
2. **Web Scraper**: Basic scraper framework capable of rotating user agents and proxies, applying rate limits, and exporting data in CSV or JSON formats.
3. **Email Automation**: Tooling to send simple or bulk templates-based emails via SMTP.
4. **System Monitor**: Real-time tracking of CPU, Memory, and Disk usage with threshold-based alerting.
5. **Task Scheduler**: Cron-like execution of standard jobs using `schedule`.
6. **Workflow Automation**: An orchestrator combining multiple actions (e.g., scrape, write file, send email).
7. **CustomTkinter GUI Dashboard**: Visual tracker of system status and module states with live-drawn Matplotlib graphs, Sidebar navigation, and dark/light theme switching. Default credentials: `admin` / `admin`.
8. **CLI Support**: Trigger workflows right from the terminal.

## Project Structure

```
automation_suite/
│
├── main.py                 # Application Entry Point (CLI & GUI caller)
├── config.py               # Config Loader
├── requirements.txt        # Dependencies
├── README.md               # Documentation
│
├── configs/
│   └── config.yaml         # User-Configurable Variables
│
├── gui/
│   └── app.py              # Tkinter Dashboard UI
│
├── modules/
│   ├── __init__.py
│   ├── workflow.py         # Advanced multi-step orchestration
│   ├── file_organizer/
│   ├── web_scraper/
│   ├── email_automation/
│   ├── system_monitor/
│   └── task_scheduler/
│
├── logs/                   # Rotating execution logs
├── templates/              # HTML/Text email templates
└── utils/                  # Common generic utilities
    ├── common.py
    └── logger.py           # Standardized logger logic
```

## Installation

1. Create a virtual environment and load requirements.
```bash
python -m venv venv
# Windows
.\venv\Scripts\activate
# Unix/Mac
source venv/bin/activate

pip install -r requirements.txt
```

2. If using Email automation, export environment variables `SENDER_EMAIL` and `SENDER_PASSWORD`.

## Usage

### Run the GUI
```bash
python main.py gui
```

### Run an Automated Workflow via CLI
```bash
python main.py workflow --url https://example.com --email test@example.com
```

### View Realtime Console System Stats
```bash
python main.py monitor
```

## Configuration

Settings (thresholds, port numbers, sleep intervals) exist inside `configs/config.yaml`.
Update these variables to best match your required environment constraints.
