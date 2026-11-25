"""Küçük yardımcılar."""

from __future__ import annotations

import sys


def fmt_int(value: float) -> str:
    """Türkçe binlik ayırıcıyla tam sayı: ``56824 -> '56.824'``."""
    return f"{round(value):,}".replace(",", ".")


def ensure_utf8_output() -> None:
    """Windows'ta çıktı bir dosyaya/boruya yönlendirildiğinde Türkçe karakterlerin
    (ı, ğ, ş ...) hata vermemesi için standart çıktıyı UTF-8'e çevirir."""
    for stream in (sys.stdout, sys.stderr):
        encoding = (getattr(stream, "encoding", "") or "").lower().replace("-", "")
        if encoding != "utf8" and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass
