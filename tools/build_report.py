"""Final raporunu (docs/09_final_rapor.md) PDF'e çevirir.

Adımlar:
1. pandoc: Markdown -> tek dosyalık HTML (grafikler gömülü, içindekiler, ``tools/report.css`` stili)
2. Chromium/Chrome (başsız): HTML -> A4 PDF (sayfa numaralı)

Gereksinimler: pandoc (https://pandoc.org) ve Chrome, Chromium ya da Edge. Tarayıcı yolu bulunamazsa
``CHROME`` ortam değişkeniyle verilebilir.

Çalıştırma:  python tools/build_report.py
Çıktı:       Amiral_Batti_Ajani_Final_Rapor.pdf (proje kökünde)
             --html ile ara HTML dosyası da saklanır.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "09_final_rapor.md"
CSS = ROOT / "tools" / "report.css"
OUTPUT = ROOT / "Amiral_Batti_Ajani_Final_Rapor.pdf"

BROWSER_CANDIDATES = [
    "chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "chrome", "msedge",
    "/opt/pw-browsers/chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def find_browser() -> str:
    if os.environ.get("CHROME"):
        return os.environ["CHROME"]
    for candidate in BROWSER_CANDIDATES:
        path = shutil.which(candidate) or (candidate if Path(candidate).is_file() else None)
        if path:
            return path
    sys.exit("Chrome/Chromium/Edge bulunamadı; yolunu CHROME ortam değişkeniyle verin.")


def build_html(html_path: Path) -> None:
    if not shutil.which("pandoc"):
        sys.exit("pandoc bulunamadı: https://pandoc.org/installing.html")
    subprocess.run(
        ["pandoc", str(SOURCE), "--standalone", "--embed-resources", "--columns=10000", "--toc", "--toc-depth=2",
         f"--resource-path={SOURCE.parent}", f"--css={CSS}", "--metadata", "pagetitle=Amiral Battı final raporu",
         "--from", "markdown+pipe_tables+implicit_figures", "--to", "html5", "-o", str(html_path)],
        check=True)


def print_pdf(browser: str, html_path: Path, pdf_path: Path) -> None:
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run(
            [browser, "--headless", "--no-sandbox", "--disable-gpu", f"--user-data-dir={profile}",
             "--no-pdf-header-footer", "--run-all-compositor-stages-before-draw",
             f"--print-to-pdf={pdf_path}", html_path.as_uri()],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=OUTPUT)
    parser.add_argument("--html", type=Path, default=None, help="ara HTML dosyasını bu yola da yaz")
    args = parser.parse_args()
    browser = find_browser()
    with tempfile.TemporaryDirectory() as tmp:
        html_path = Path(tmp) / "rapor.html"
        build_html(html_path)
        if args.html:
            shutil.copyfile(html_path, args.html)
        print_pdf(browser, html_path, args.out.resolve())
    print(f"Yazıldı: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
