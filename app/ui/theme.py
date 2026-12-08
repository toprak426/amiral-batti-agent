"""Arayüzün renkleri ve stil sayfası (açık tema, lacivert vurgu)."""

from __future__ import annotations

NAVY = "#0b2e59"
NAVY_2 = "#1c4a80"
SEA = "#2a78d6"
INK = "#14213d"
MUTED = "#5b6676"
LINE = "#d9e1ec"
SURFACE = "#ffffff"
PAGE = "#f5f7fb"

WATER = "#e4edf8"        # bilinmeyen hücre
MISS = "#eef1f5"         # ıskalama
MISS_DOT = "#8d98a8"
HIT = "#f26b3a"          # isabet (batmamış gemi)
SUNK = "#b3261e"         # batan gemi
SHIP = "#3d5675"         # gizli gemi (gösterilirken)
BEST = "#0f8a5f"         # en olası hücre çerçevesi
GOLD = "#f5b301"

# Olasılık haritası için sıralı mavi rampa (rapor grafikleriyle aynı).
BLUE_RAMP = ["#f4f8fd", "#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#2a78d6", "#1c5cab", "#104281", "#0d366b"]

CSS = f"""
<style>
:root {{
  --ab-navy: {NAVY}; --ab-navy-2: {NAVY_2}; --ab-ink: {INK}; --ab-muted: {MUTED};
  --ab-line: {LINE}; --ab-hit: {HIT}; --ab-sunk: {SUNK}; --ab-best: {BEST};
}}
.block-container {{ padding-top: 4.2rem; padding-bottom: 2.5rem; max-width: 1380px; }}
h1, h2, h3 {{ letter-spacing: -0.01em; }}

/* Üst bant */
.ab-hero {{
  display: flex; align-items: center; justify-content: space-between; gap: 1.5rem;
  background: linear-gradient(120deg, {NAVY} 0%, {NAVY_2} 70%, #24609f 100%);
  color: #fff; border-radius: 14px; padding: 1.05rem 1.5rem; margin: 0 0 1.1rem 0;
  box-shadow: 0 6px 18px rgba(11, 46, 89, 0.16);
}}
.ab-hero-left {{ display: flex; align-items: center; gap: 0.95rem; }}
.ab-hero-logo {{
  width: 46px; height: 46px; border-radius: 12px; background: rgba(255,255,255,0.12);
  display: grid; place-items: center; flex: none;
}}
.ab-hero h1 {{ font-size: 1.45rem; line-height: 1.2; margin: 0; padding: 0; color: #fff; font-weight: 700; }}
.ab-hero p {{ margin: 0.15rem 0 0 0; color: rgba(255,255,255,0.78); font-size: 0.92rem; }}
.ab-hero-chips {{ display: flex; flex-wrap: wrap; gap: 0.4rem; justify-content: flex-end; }}
.ab-chip {{
  background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.22); color: #fff;
  padding: 0.22rem 0.65rem; border-radius: 999px; font-size: 0.8rem; white-space: nowrap;
}}

/* Kartlar */
.ab-card {{
  background: {SURFACE}; border: 1px solid {LINE}; border-radius: 12px; padding: 1rem 1.1rem;
  box-shadow: 0 1px 2px rgba(20, 33, 61, 0.04);
}}
.ab-card + .ab-card {{ margin-top: 0.8rem; }}
.ab-card-title {{
  font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.06em; color: {MUTED};
  font-weight: 600; margin: 0 0 0.55rem 0;
}}
.ab-board-title {{ display: flex; align-items: baseline; justify-content: space-between; gap: 1rem;
  margin: 0 0 0.6rem 0; }}
.ab-board-title h3 {{ font-size: 1.05rem; margin: 0; padding: 0; color: {INK}; }}
.ab-board-title span {{ font-size: 0.85rem; color: {MUTED}; }}

/* İstatistik kartları */
.ab-stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(92px, 1fr)); gap: 0.6rem; }}
.ab-stat {{ background: {SURFACE}; border: 1px solid {LINE}; border-radius: 12px; padding: 0.7rem 0.8rem; }}
.ab-stat-label {{ font-size: 0.72rem; color: {MUTED}; text-transform: uppercase; letter-spacing: 0.04em;
  font-weight: 600; white-space: nowrap; }}
.ab-stat-value {{ font-size: 1.7rem; font-weight: 700; color: {INK}; line-height: 1.15; margin-top: 0.15rem;
  font-variant-numeric: tabular-nums; }}
.ab-stat-sub {{ font-size: 0.78rem; color: {MUTED}; margin-top: 0.1rem; }}
.ab-stat.accent {{ border-left: 4px solid {NAVY}; }}
.ab-stat.good .ab-stat-value {{ color: {BEST}; }}

/* Karar kartı */
.ab-decision {{ display: flex; align-items: center; gap: 0.9rem; }}
.ab-decision-cell {{
  min-width: 64px; height: 64px; border-radius: 12px; background: {NAVY}; color: #fff;
  display: grid; place-items: center; font-size: 1.45rem; font-weight: 700;
}}
.ab-decision-body {{ font-size: 0.9rem; color: {INK}; line-height: 1.45; display: flex; flex-direction: column;
                     align-items: flex-start; gap: 0.3rem; }}
.ab-row {{ display: flex; flex-wrap: wrap; align-items: center; gap: 0.45rem; }}
.ab-decision-body b {{ font-variant-numeric: tabular-nums; }}
.ab-muted {{ color: {MUTED}; }}
.ab-pill {{ display: inline-block; padding: 0.08rem 0.5rem; border-radius: 999px; font-size: 0.76rem;
  font-weight: 600; background: #e7eef8; color: {NAVY}; }}
.ab-pill.mc {{ background: #efe8fb; color: #5b34b8; }}
.ab-pill.exact {{ background: #e3f4ec; color: #0b6e4a; }}
.ab-pill.miss {{ background: #eef1f5; color: #4a5566; }}
.ab-pill.hit {{ background: #fde9e1; color: #b8461b; }}
.ab-pill.sunk {{ background: #f8dedc; color: {SUNK}; }}

/* Filo */
.ab-fleet {{ display: grid; gap: 0.42rem; }}
.ab-ship {{ display: flex; align-items: center; gap: 0.6rem; font-size: 0.86rem; color: {INK}; }}
.ab-ship-cells {{ display: flex; gap: 3px; min-width: 112px; }}
.ab-ship-cells i {{ width: 18px; height: 18px; border-radius: 4px; background: #dfe7f2;
  border: 1.5px solid #b9c7da; display: block; }}
.ab-ship.sunk .ab-ship-cells i {{ background: {SUNK}; border-color: {SUNK}; }}
.ab-ship.sunk span {{ color: {SUNK}; font-weight: 600; }}

/* Lejant */
.ab-legend {{ display: flex; flex-wrap: wrap; gap: 0.35rem 0.9rem; font-size: 0.8rem; color: {MUTED};
  margin-top: 0.55rem; justify-content: center; }}
.ab-legend span {{ display: inline-flex; align-items: center; gap: 0.35rem; }}
.ab-legend i {{ width: 13px; height: 13px; border-radius: 3px; display: inline-block; }}

/* Bantlar */
.ab-banner {{ border-radius: 12px; padding: 0.85rem 1.1rem; font-size: 0.98rem; margin: 0 0 0.9rem 0;
  display: flex; align-items: center; gap: 0.7rem; }}
.ab-banner.win {{ background: #e5f5ee; border: 1px solid #b6e2cd; color: #0b5c3e; }}
.ab-banner.lose {{ background: #fbe9e7; border: 1px solid #f1c3bd; color: #8c1d17; }}
.ab-banner.info {{ background: #e9f0fa; border: 1px solid #c9d8ee; color: {NAVY}; }}
.ab-banner b {{ font-weight: 700; }}

/* Skor tablosu */
.ab-score {{ display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 1rem;
  background: {SURFACE}; border: 1px solid {LINE}; border-radius: 14px; padding: 0.8rem 1.2rem;
  margin-bottom: 0.9rem; }}
.ab-score-side {{ display: flex; flex-direction: column; gap: 0.1rem; }}
.ab-score-side.right {{ align-items: flex-end; text-align: right; }}
.ab-score-name {{ font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.06em; color: {MUTED};
  font-weight: 600; }}
.ab-score-value {{ font-size: 1.9rem; font-weight: 750; color: {INK}; line-height: 1.1;
  font-variant-numeric: tabular-nums; }}
.ab-score-mid {{ text-align: center; font-size: 0.85rem; color: {MUTED}; }}
.ab-score-mid b {{ display: block; color: {NAVY}; font-size: 1rem; }}
.ab-turn {{ display: inline-block; margin-left: 0.4rem; padding: 0.05rem 0.5rem; border-radius: 999px;
  text-transform: none; letter-spacing: 0;
  background: {NAVY}; color: #fff; font-size: 0.74rem; font-weight: 600; }}

/* Adımlar (hakkında) */
.ab-steps {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 0.7rem; }}
.ab-step {{ background: {SURFACE}; border: 1px solid {LINE}; border-radius: 12px; padding: 0.9rem 1rem; }}
.ab-step-num {{ width: 28px; height: 28px; border-radius: 8px; background: {NAVY}; color: #fff;
  display: grid; place-items: center; font-weight: 700; font-size: 0.9rem; margin-bottom: 0.5rem; }}
.ab-step h4 {{ margin: 0 0 0.3rem 0; padding: 0; font-size: 0.98rem; color: {INK}; }}
.ab-step p {{ margin: 0; font-size: 0.86rem; color: {MUTED}; line-height: 1.45; }}

/* Düğmeler */
.stButton > button, .stDownloadButton > button {{ font-weight: 600; }}

/* Ajana karşı: tıklanabilir hücreler */
.st-key-pvp-grid, .st-key-pvp-grid [data-testid="stHorizontalBlock"] {{ gap: 4px !important; }}
.st-key-pvp-grid [data-testid="stColumn"] {{ min-width: 0 !important; }}
.st-key-pvp-grid [data-testid="stVerticalBlock"] {{ gap: 4px !important; }}
.st-key-pvp-grid .stTooltipIcon, .st-key-pvp-grid [data-testid="stTooltipHoverTarget"] {{ width: 100%; }}
.st-key-pvp-grid .stButton button {{
  aspect-ratio: 1 / 1; min-height: 0; height: auto; width: 100%; padding: 0; border-radius: 7px;
  font-size: 1.05rem; line-height: 1; border: 1.5px solid #c6d5e8; background: {WATER}; color: {NAVY};
  transition: transform 80ms ease, background 120ms ease;
}}
.st-key-pvp-grid .stButton button:hover:enabled {{ background: #c9dcf3; border-color: {NAVY_2};
  transform: translateY(-1px); }}
.st-key-pvp-grid .stButton button:disabled {{ opacity: 1; cursor: default; }}
.st-key-pvp-grid div[class*="st-key-pvp-miss-"] button {{ border-color: #dde3ea;
  background: radial-gradient(circle, {MISS_DOT} 0 5px, {MISS} 5.5px); }}
.st-key-pvp-grid div[class*="st-key-pvp-hit-"] button p,
.st-key-pvp-grid div[class*="st-key-pvp-sunk-"] button p {{ font-size: 1.25rem !important; font-weight: 700; }}
.st-key-pvp-grid div[class*="st-key-pvp-hit-"] button {{ background: {HIT}; border-color: {HIT}; color: #fff; }}
.st-key-pvp-grid div[class*="st-key-pvp-sunk-"] button {{ background: {SUNK}; border-color: {SUNK}; color: #fff; }}
.st-key-pvp-grid div[class*="st-key-pvp-ship-"] button {{ background: {SHIP}; border-color: {SHIP}; color: #fff; }}
.ab-axis {{ text-align: center; font-size: 0.78rem; color: {MUTED}; font-weight: 600; padding-top: 0.45rem; }}

/* Yan menü */
section[data-testid="stSidebar"] .ab-side-title {{ font-size: 0.74rem; text-transform: uppercase;
  letter-spacing: 0.07em; color: {MUTED}; font-weight: 700; margin: 0.6rem 0 0.2rem 0; }}
section[data-testid="stSidebar"] .ab-side-foot {{ font-size: 0.78rem; color: {MUTED}; margin-top: 1.2rem;
  line-height: 1.45; }}
</style>
"""

ANCHOR_SVG = (
    "<svg width='26' height='26' viewBox='0 0 24 24' fill='none' stroke='white' stroke-width='1.9' "
    "stroke-linecap='round' stroke-linejoin='round'><circle cx='12' cy='5' r='2.2'/>"
    "<path d='M12 7.2V21'/><path d='M7.5 11h9'/><path d='M4 14.5c.6 3.6 4 6.5 8 6.5s7.4-2.9 8-6.5'/>"
    "<path d='M4 14.5l-1.5 1.6M4 14.5l1.8 1.2M20 14.5l1.5 1.6M20 14.5l-1.8 1.2'/></svg>"
)
