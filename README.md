# DocToMD — Document to Markdown Converter

A modern Windows desktop application that converts `.docx` and `.pdf` files to Markdown using [Pandoc](https://pandoc.org/).

---

## Prerequisites

| Requirement | Notes |
|-------------|-------|
| **Python 3.9+** | https://www.python.org/downloads/ — check *Add Python to PATH* |
| **Pandoc** | https://pandoc.org/installing.html — must be in system PATH |

---

## One-Click Build

```
double-click build.bat
```

The script will:
1. Verify Python is available
2. Install `PyQt5` and other dependencies from `requirements.txt`
3. Install `PyInstaller`
4. Compile a standalone `dist\DocToMD.exe`

After a successful build, distribute **only** `dist\DocToMD.exe`.  
> Note: The target machine must have **Pandoc** installed.

---

## Running from Source

```bash
pip install -r requirements.txt
python main.py
```

---

## Features

- **Drag & Drop** — drop `.docx` / `.pdf` files directly onto the window
- **Multi-file** — add and convert multiple files in one batch
- **Editable output names** — double-click the *Output Name* column to rename before converting
- **Flexible save location** — leave blank to save next to the source, or choose a single output folder
- **Live status** — each file shows Pending / Processing / Done / Failed
- **Progress bar** — real-time progress during batch conversion
- **Error reporting** — per-file error messages and a summary popup

---

## Project Structure

```
/
├── main.py          # Entry point
├── ui.py            # PyQt5 GUI (MainWindow, DropZone, ConversionWorker)
├── converter.py     # Pandoc subprocess wrapper
├── requirements.txt
├── build.bat        # One-click build → dist/DocToMD.exe
└── README.md
```

---

## Conversion Commands Used

**Word (.docx):**
```
pandoc "input.docx" -o "output.md" --wrap=none
```

**PDF (.pdf):**
```
pandoc "input.pdf" -o "output.md" --wrap=none
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| *Pandoc not found* | Install from pandoc.org and restart the app / terminal |
| *PyQt5 install fails* | Upgrade pip: `python -m pip install --upgrade pip` |
| *PDF conversion poor quality* | PDFs with scanned images are not text-extractable by Pandoc |
| *Build fails* | Ensure Python Scripts folder is in PATH; try running as Administrator |
