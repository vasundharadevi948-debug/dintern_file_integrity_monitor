# File Integrity Monitor

A local Python + Streamlit tool that creates a SHA-256 baseline and detects added, modified and deleted files.

## Features
- SHA-256 hashing of files.
- Baseline saved as JSON.
- Added / modified / deleted file detection.
- UTC timestamps for detected changes.
- CSV and TXT report downloads.
- Harmless sample files and unit tests.

## Setup (Windows PowerShell)
```powershell
python -m venv venv
venv\\Scripts\\activate
pip install -r requirements.txt
streamlit run app.py
```

## Tests
```powershell
python -m unittest discover -s tests -v
```

## Demo
1. Create a baseline for the default `test_files` folder.
2. Add a harmless file and compare: it should be ADDED.
3. Edit `sample.txt` and compare: it should be MODIFIED.
4. Delete `delete_me.txt` and compare: it should be DELETED.
5. Download the report.

Keep `baseline.json` outside the monitored directory. Use only folders you own or are authorized to monitor. SHA-256 detects changes but does not prevent them; protect the baseline from unauthorized replacement.
