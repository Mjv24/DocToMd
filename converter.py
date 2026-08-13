import subprocess
import os
import sys
import shutil
from pathlib import Path


# -- Pandoc -------------------------------------------------------------------

def find_pandoc():
    pandoc = shutil.which("pandoc")
    if pandoc:
        return pandoc
    for path in [
        r"C:\Program Files\Pandoc\pandoc.exe",
        r"C:\Program Files (x86)\Pandoc\pandoc.exe",
        os.path.expanduser(r"~\AppData\Local\Pandoc\pandoc.exe"),
    ]:
        if os.path.isfile(path):
            return path
    return None


def _convert_docx(input_path, output_path, pandoc):
    cmd = [pandoc, input_path, "-o", output_path, "--wrap=none"]
    try:
        flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        result = subprocess.run(cmd, capture_output=True, text=True,
                                timeout=120, creationflags=flags)
        if result.returncode == 0:
            return True, "Converted successfully -> " + output_path
        return False, "Pandoc error: " + (result.stderr.strip() or "unknown")
    except subprocess.TimeoutExpired:
        return False, "Conversion timed out (>120s)."
    except Exception as e:
        return False, "Error: " + str(e)


# -- PDF via pdfminer.six -----------------------------------------------------

def _ensure_pdfminer():
    """Try to import pdfminer; auto-install if missing. Returns (ok, error_msg)."""
    try:
        import pdfminer.high_level  # noqa
        return True, ""
    except ImportError:
        pass
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "pdfminer.six", "--quiet"],
            check=True, capture_output=True, timeout=120,
        )
        import importlib
        import pdfminer.high_level  # noqa
        return True, ""
    except subprocess.CalledProcessError as e:
        stderr = e.stderr.decode() if isinstance(e.stderr, bytes) else str(e.stderr)
        return False, "pip install failed: " + stderr
    except ImportError:
        return False, "pdfminer.six installed but import still failed -- restart the app."
    except Exception as e:
        return False, "Auto-install error: " + str(e)


def _convert_pdf(input_path, output_path):
    ok, err = _ensure_pdfminer()
    if not ok:
        return False, (
            "pdfminer.six is not available.\n"
            + err + "\n\n"
            "Fix: open Command Prompt and run:\n"
            "  pip install pdfminer.six\n"
            "then restart DocToMD."
        )

    try:
        from pdfminer.high_level import extract_pages
        from pdfminer.layout import LTTextContainer, LTTextLine, LTChar
    except Exception as e:
        return False, "pdfminer import error: " + str(e)

    try:
        md_lines = []

        for page_num, page_layout in enumerate(extract_pages(input_path), 1):
            if page_num > 1:
                md_lines.append("\n---\n")

            for element in page_layout:
                if not isinstance(element, LTTextContainer):
                    continue

                block_text = ""
                block_fontsize = None

                for line in element:
                    if not isinstance(line, LTTextLine):
                        continue
                    line_text = ""
                    line_size = None
                    for char in line:
                        if isinstance(char, LTChar):
                            line_text += char.get_text()
                            if line_size is None:
                                line_size = round(char.size)
                        elif hasattr(char, "get_text"):
                            line_text += char.get_text()
                    stripped = line_text.rstrip("\n")
                    if stripped.strip():
                        block_text += stripped + "\n"
                        if block_fontsize is None and line_size:
                            block_fontsize = line_size

                block_text = block_text.strip()
                if not block_text:
                    continue

                if block_fontsize and block_fontsize >= 18:
                    md_lines.append("\n# " + block_text + "\n")
                elif block_fontsize and block_fontsize >= 15:
                    md_lines.append("\n## " + block_text + "\n")
                elif block_fontsize and block_fontsize >= 13:
                    md_lines.append("\n### " + block_text + "\n")
                else:
                    para = " ".join(block_text.splitlines())
                    md_lines.append("\n" + para + "\n")

        if not md_lines:
            return False, (
                "No text found in PDF.\n"
                "The file may be a scanned/image-based PDF -- OCR is needed for those."
            )

        out_dir = os.path.dirname(output_path)
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(md_lines).strip() + "\n")

        return True, "Converted successfully -> " + output_path

    except Exception as e:
        return False, "PDF extraction error: " + str(e)


# -- Public entry point -------------------------------------------------------

def convert_file(input_path, output_path):
    input_path  = str(Path(input_path).resolve())
    output_path = str(Path(output_path).resolve())
    ext = Path(input_path).suffix.lower()

    if ext not in (".docx", ".pdf"):
        return False, "Unsupported file type: " + ext

    out_dir = os.path.dirname(output_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    if ext == ".docx":
        pandoc = find_pandoc()
        if not pandoc:
            return False, (
                "Pandoc not found.\n"
                "Install it from https://pandoc.org then restart DocToMD."
            )
        return _convert_docx(input_path, output_path, pandoc)

    return _convert_pdf(input_path, output_path)
