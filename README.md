# NEWS_DATA

This project collects news data from several Bangla news websites and stores output in text and CSV files.

## Prerequisites

- Python 3.10 or newer
- Git

## Quick Start

1. Clone or fork the repository, then open a terminal in the project folder.
2. Create a virtual environment.
3. Install dependencies.
4. Install Playwright browser binaries.

### Windows PowerShell

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m playwright install
```

### Linux or macOS

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m playwright install
```

## Run

Run any scraper script directly.

### Example Commands

```bash
python prothomalo.py
python kalerkantha.py
python somokal.py
python naya_digonto.py
```

Then run converter if needed:

```bash
python converter.py
```

## Notes

- If Playwright scripts fail on first run, run `python -m playwright install` again.
- Do not commit the local virtual environment folder (`venv`).
