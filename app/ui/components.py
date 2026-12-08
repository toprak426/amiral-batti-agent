"""Sayfalarda ortak kullanılan HTML parçaları (kartlar, filo durumu, karar kartı, bantlar)."""

from __future__ import annotations

from collections import Counter
from html import escape

from amiral_batti.agents.probabilistic import APPROX, EXACT, METHOD_LABELS, MONTE_CARLO
from amiral_batti.board import ShotOutcome, ShotResult
from amiral_batti.observation import Observation
from amiral_batti.utils import fmt_int

from .board import fmt_p
from .theme import ANCHOR_SVG

RESULT_PILL = {ShotResult.MISS: ("miss", "ıskalama"), ShotResult.HIT: ("hit", "isabet"),
               ShotResult.SUNK: ("sunk", "battı")}


def tr_num(value: float, digits: int = 1) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def hero(chips: list[str]) -> str:
    chip_html = "".join(f"<span class='ab-chip'>{escape(c)}</span>" for c in chips)
    return (
        "<div class='ab-hero'><div class='ab-hero-left'>"
        f"<div class='ab-hero-logo'>{ANCHOR_SVG}</div>"
        "<div><h1>Amiral Battı · Olasılıksal Gemi Bulma Ajanı</h1>"
        "<p>Kısıt tatmini (CSP) + hücre olasılığı + Monte Carlo örnekleme · Yapay Zekâ dersi, Grup 2</p></div>"
        f"</div><div class='ab-hero-chips'>{chip_html}</div></div>"
    )


def stat_cards(items: list[tuple[str, str, str | None, str]]) -> str:
    """``(etiket, değer, alt yazı, ek sınıf)`` listesinden istatistik kartları."""
    cards = []
    for label, value, sub, extra in items:
        sub_html = f"<div class='ab-stat-sub'>{sub}</div>" if sub else ""
        cards.append(f"<div class='ab-stat {extra}'><div class='ab-stat-label'>{label}</div>"
                     f"<div class='ab-stat-value'>{value}</div>{sub_html}</div>")
    return "<div class='ab-stats'>" + "".join(cards) + "</div>"


def game_stats(obs: Observation) -> str:
    hits = len(obs.hits)
    shots = obs.num_shots
    rate = f"%{tr_num(100 * hits / shots, 0)} isabet" if shots else "henüz yok"
    return stat_cards([
        ("Atış", str(shots), rate, "accent"),
        ("İsabet", str(hits), f"/ {sum(obs.ship_lengths)} gemi hücresi", ""),
        ("Iskalama", str(len(obs.misses)), None, ""),
        ("Batan gemi", f"{len(obs.sunk_ships)}/{len(obs.ship_lengths)}", None, ""),
    ])


def fleet_status(obs: Observation, title: str = "Filo durumu") -> str:
    """Gemilerin listesi: batanlar kırmızı, aranmakta olanlar açık."""
    sunk = Counter(p.length for p in obs.sunk_ships)
    rows = []
    for length in obs.ship_lengths:
        is_sunk = sunk[length] > 0
        if is_sunk:
            sunk[length] -= 1
        cells = "".join("<i></i>" for _ in range(length))
        state = "battı" if is_sunk else "aranıyor"
        rows.append(f"<div class='ab-ship {'sunk' if is_sunk else ''}'><div class='ab-ship-cells'>{cells}</div>"
                    f"<span>{length}'lik gemi · {state}</span></div>")
    return (f"<div class='ab-card'><div class='ab-card-title'>{title}</div>"
            f"<div class='ab-fleet'>{''.join(rows)}</div></div>")


def method_pill(method: str | None) -> str:
    if method == EXACT:
        return "<span class='ab-pill exact'>tam sayım (CSP)</span>"
    if method == MONTE_CARLO:
        return "<span class='ab-pill mc'>Monte Carlo</span>"
    if method == APPROX:
        return "<span class='ab-pill'>yaklaşık yoğunluk</span>"
    return ""


def decision_card(agent, last: ShotOutcome | None, title: str = "Ajanın son kararı") -> str:
    """Ajanın son atışı; olasılık haritası kullanan ajanlarda yöntem ve olasılık da gösterilir."""
    if last is None:
        body = "<div class='ab-muted'>Ajan henüz atış yapmadı. <b>1 atış</b> ya da <b>Oynat</b> ile başlatın.</div>"
        return f"<div class='ab-card'><div class='ab-card-title'>{title}</div>{body}</div>"
    css, text = RESULT_PILL[last.result]
    result = f"<span class='ab-pill {css}'>{text}</span>"
    if last.sunk_ship is not None:
        result += f" <span class='ab-muted'>{last.sunk_ship.length}'lik gemi ({last.sunk_ship.label})</span>"
    pmap = getattr(agent, "last_map", None)
    method = getattr(agent, "last_method", None)
    if pmap is not None and method is not None:
        if method == EXACT:
            basis = f"{fmt_int(pmap.total)} tutarlı yerleşimin tam sayımı"
            prob = f"P = <b>{fmt_p(pmap.probability(last.cell), 3)}</b>"
        elif method == MONTE_CARLO:
            basis = f"{fmt_int(pmap.total)} düzgün Monte Carlo örneği"
            prob = f"P ≈ <b>{fmt_p(pmap.probability(last.cell), 2)}</b>"
        else:
            basis = METHOD_LABELS[APPROX] + " (göreli puan)"
            prob = ""
        detail = (f"<div class='ab-row'>{method_pill(method)} {prob}</div><div class='ab-muted'>Dayanak: {basis}. "
                  "Ateş edilmemiş hücreler arasında en olası hücre seçildi.</div>")
    else:
        detail = "<div class='ab-muted'>Bu ajan olasılık haritası kullanmaz; kuralına göre seçer.</div>"
    body = (f"<div class='ab-decision'><div class='ab-decision-cell'>{last.label}</div>"
            f"<div class='ab-decision-body'><div class='ab-row'>{result}</div>{detail}</div></div>")
    return f"<div class='ab-card'><div class='ab-card-title'>{title}</div>{body}</div>"


def banner(kind: str, html: str, icon: str = "") -> str:
    return f"<div class='ab-banner {kind}'>{icon}<div>{html}</div></div>"


def board_title(title: str, sub: str = "") -> str:
    return f"<div class='ab-board-title'><h3>{title}</h3><span>{sub}</span></div>"


def history_rows(history: list[ShotOutcome], limit: int = 12) -> list[dict]:
    rows = []
    for i, o in reversed(list(enumerate(history, start=1))):
        rows.append({"#": i, "Hücre": o.label, "Sonuç": RESULT_PILL[o.result][1],
                     "Batan gemi": f"{o.sunk_ship.length}'lik {o.sunk_ship.label}" if o.sunk_ship else ""})
        if len(rows) >= limit:
            break
    return rows
