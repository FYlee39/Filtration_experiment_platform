# Filtration Experiment Platform

Desktop application for recording and analyzing plate-and-frame filtration
experiments. The project combines a Tkinter GUI, serial-scale data collection,
linear fitting for filtration calculations, local report export, and optional
FTP upload/download for experiment files.

This repository appears to come from an applied lab project. The core source is
plain Python and can be reviewed without rebuilding the bundled executable.

## What The App Does

- Collects student and experiment metadata through a Tkinter interface.
- Reads filtrate mass from a serial-connected scale.
- Records filtrate mass and elapsed time during an experiment.
- Fits a linear relationship for `dt/dq` versus filtrate volume.
- Saves a CSV report and generated figure locally.
- Optionally uploads/downloads zipped reports through FTP.
- Can be packaged as a Windows executable with PyInstaller.

## Repository Structure

```text
.
|-- FEP.py                 # Main Tkinter GUI application
|-- read_data.py           # Serial scale reader and parsing logic
|-- compute.py             # Linear fitting and report formatting helpers
|-- save_in_file.py        # Local save and FTP upload/download helpers
|-- turn_zip.py            # Zip compression/extraction helpers
|-- *_jpg.py               # Base64-encoded GUI image assets
|-- FEP.spec               # PyInstaller spec file
|-- tests/                 # Lightweight unit tests
|-- requirements.txt
`-- README.md
```

The existing `build/` and `dist/` folders are generated PyInstaller artifacts.
They are useful as historical outputs, but new builds should generally be kept
out of version control.

## Setup

Python 3.9+ is recommended.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On macOS or Linux:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run The App

```powershell
python FEP.py
```

The serial scale defaults to `COM3` in the GUI. Change the port in the app before
starting an experiment if your scale is connected elsewhere.

## FTP Configuration

FTP upload/download is optional. Configure credentials in administrator mode, or
set environment variables before launching the app:

```powershell
$env:FEP_FTP_HOST = "example.com"
$env:FEP_FTP_PORT = "21"
$env:FEP_FTP_USER = "username"
$env:FEP_FTP_PASSWORD = "password"
python FEP.py
```

## Run Tests

The tests focus on non-GUI logic that can run without lab hardware:

```powershell
python -m unittest discover -s tests
```

Syntax check:

```powershell
python -m py_compile compute.py read_data.py save_in_file.py turn_zip.py Linear_regression.py
```

## Build Executable

If PyInstaller is installed, rebuild the Windows executable with:

```powershell
pyinstaller FEP.spec
```

## Technical Notes

- Linear fitting now uses least squares instead of an explicit matrix inverse.
- Serial scale parsing is isolated in `parse_serial_mass`, which makes the
  hardware-facing behavior easier to test.
- FTP credentials are read from environment variables or administrator input
  instead of being hard-coded as GUI defaults.
