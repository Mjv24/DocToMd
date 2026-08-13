# DocToMD — Document to Markdown Converter

A Windows desktop app that converts `.docx` and `.pdf` files to Markdown — drag, drop, batch convert.

Built because most doc→Markdown tools handle Word cleanly but fall back to flat, structureless text for PDFs. DocToMD uses [Pandoc](https://pandoc.org/) for `.docx` (which already preserves headings/lists/tables well) and a custom [`pdfminer.six`](https://pdfminersix.readthedocs.io/)-based pipeline for `.pdf`, since PDFs carry no semantic structure to hand off to Pandoc in the first place.

---

## Download & Run (no setup required)

1. Download this repository — **Code → Download ZIP** (or `git clone https://github.com/Mjv24/DocToMD.git`), then extract if zipped.
2. Open the **`dist`** folder.
3. Double-click **`DocToMD.exe`** to launch. No Python install needed.

> **Note:** `.pdf` conversion works standalone out of the box. `.docx` conversion still requires [Pandoc](https://pandoc.org/installing.html) to be installed on your machine and in your system PATH — the packaged `.exe` doesn't bundle it.

---

## How PDF conversion works

Pandoc can't reconstruct headings from a PDF — a PDF only knows about character positions and font sizes, not "this is an H2." So for PDFs, DocToMD:

1. Walks each page's layout tree via `pdfminer.six` (`extract_pages`), grouping characters into text lines and blocks.
2. Records the dominant font size per block.
3. Buckets that size into a heading level — `≥18pt → H1`, `≥15pt → H2`, `≥13pt → H3`, otherwise a paragraph — to rebuild a readable Markdown hierarchy instead of one flat wall of text.
4. Falls back to a clear error if the PDF has no extractable text (i.e. it's scanned/image-based and would need OCR).

`.docx` conversion, by contrast, is a straight Pandoc subprocess call — Pandoc already does that job well, so there's no reason to reinvent it.

---

## Features

- **Drag & Drop** — drop `.docx` / `.pdf` files directly onto the window
- **Multi-file** — add and convert multiple files in one batch
- **Editable output names** — double-click the *Output Name* column to rename before converting
- **Flexible save location** — leave blank to save next to the source, or choose a single output folder
- **Live status** — each file shows Pending / Processing / Done / Failed
- **Progress bar** — real-time progress during batch conversion, run off the UI thread
- **Error reporting** — per-file error messages and a summary popup

---

## For Developers

The sections below are for running from source or rebuilding the `.exe` yourself — skip these if you just want to use the app.

## Prerequisites

| Requirement | Notes |
|-------------|-------|
| **Python 3.9+** | https://www.python.org/downloads/ — check *Add Python to PATH* |
| **Pandoc** | https://pandoc.org/installing.html — required for `.docx` conversion; must be in system PATH |

`.pdf` conversion only needs `pdfminer.six` (installed via `requirements.txt`, or bundled automatically in the packaged `.exe`).

---

## Running from Source

```bash
pip install -r requirements.txt
python main.py
```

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
> Note: `.docx` conversion on the target machine still requires **Pandoc** to be installed separately — PDF conversion works standalone since `pdfminer.six` is bundled into the `.exe`.

---

## Project Structure

```
/
├── main.py          # Entry point
├── ui.py            # PyQt5 GUI — MainWindow, DropZone, ConversionWorker (QThread)
├── converter.py     # Conversion logic — Pandoc subprocess (docx) + pdfminer pipeline (pdf)
├── requirements.txt
├── build.bat         # One-click build → dist/DocToMD.exe
├── dist/
│   └── DocToMD.exe  # Prebuilt — download & run, no Python needed
└── README.md
```

`converter.py` has no PyQt dependency — `convert_file(input_path, output_path)` is a plain function that can be tested, scripted, or reused outside the GUI entirely.

---

## Conversion Commands / Methods Used

**Word (`.docx`)** — Pandoc subprocess:
```
pandoc "input.docx" -o "output.md" --wrap=none
```

**PDF (`.pdf`)** — no Pandoc involved; a custom `pdfminer.six` extraction pipeline (see [How PDF conversion works](#how-pdf-conversion-works) above) reconstructs heading structure from font sizes.

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| *Pandoc not found* | Install from pandoc.org and restart the app / terminal |
| *PyQt5 install fails* | Upgrade pip: `python -m pip install --upgrade pip` |
| *PDF conversion poor quality* | Scanned/image-based PDFs have no extractable text — OCR would be needed first |
| *First PDF conversion run from source pauses briefly* | If `pdfminer.six` isn't already installed, the app installs it automatically on first use — run `pip install -r requirements.txt` beforehand to skip this |
| *Build fails* | Ensure Python's `Scripts` folder is in PATH; try running as Administrator |
