"""Demo arayüzü: SVG tahta çizici ve sayfaların duman testleri (streamlit kurulu değilse atlanır)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

pytest.importorskip("streamlit")

from streamlit.testing.v1 import AppTest  # noqa: E402

from amiral_batti.agents import ProbabilisticAgent  # noqa: E402
from amiral_batti.config import get_config  # noqa: E402
from amiral_batti.generator import generate_board  # noqa: E402
from amiral_batti.observation import Observation  # noqa: E402

from app.ui.board import board_svg, fmt_p, legend_html, ramp_color  # noqa: E402

APP = str(Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py")
PAGES = ["views/canli_oyun.py", "views/ajana_karsi.py", "views/ajan_yarisi.py", "views/kayit_izleme.py",
         "views/sonuclar.py", "views/hakkinda.py"]


def _board_and_obs(name: str = "6x6", seed: str = "test"):
    board = generate_board(get_config(name), seed=seed)
    return board, Observation.for_board(board)


# ----------------------------------------------------------------- SVG çizici

def test_board_svg_draws_one_cell_per_square_with_tooltips():
    _, obs = _board_and_obs()
    svg = board_svg(obs)
    assert svg.startswith("<svg") and svg.endswith("</svg>")
    assert svg.count("<title>") == 36
    assert "<title>A1</title>" in svg and "<title>F6</title>" in svg


def test_board_svg_marks_shots_and_last_cell():
    board, obs = _board_and_obs()
    ship_cell = board.placements[0].cells[0]
    empty_cell = next((r, c) for r in range(6) for c in range(6) if board.ship_at((r, c)) is None)
    obs.apply(board.fire(ship_cell))
    obs.apply(board.fire(empty_cell))
    svg = board_svg(obs, last=empty_cell)
    assert "<circle" in svg                       # ıskalama noktası
    assert "<path" in svg                         # isabet çarpısı
    assert "stroke-width='3.2'" in svg            # son atış çerçevesi


def test_board_svg_shows_hidden_ships_only_when_board_given():
    board, obs = _board_and_obs()
    hidden = board_svg(obs)
    shown = board_svg(obs, board=board)
    # her gemi için bir gövde dikdörtgeni eklenir
    assert shown.count("<rect") - hidden.count("<rect") == len(board.placements)


def test_board_svg_heat_map_prints_probabilities():
    _, obs = _board_and_obs()
    _, pmap = ProbabilisticAgent(seed=0).compute_map(obs)
    svg = board_svg(obs, pmap=pmap)
    assert "olasılık" in svg
    values = re.findall(r">(\d,\d\d)</text>", svg)
    assert values and all(0.0 <= float(v.replace(",", ".")) <= 1.0 for v in values)


def test_ramp_color_and_fmt_p():
    assert ramp_color(0.0) != ramp_color(0.75)
    assert ramp_color(5.0) == ramp_color(0.75)    # 0,75 üstü en koyu ton
    assert fmt_p(0.245) == "0,24" or fmt_p(0.245) == "0,25"
    assert fmt_p(1.0, 3) == "1,000"


def test_legend_lists_heat_entries_only_with_heat_map():
    assert "olasılık" not in legend_html()
    assert "olasılık" in legend_html(heat=True)
    assert "gizli gemi" in legend_html(ships=True)


# ----------------------------------------------------------------- sayfalar

def _open(page: str) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=120)
    at.run()
    if page != PAGES[0]:
        at.switch_page(page)
        at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def _page_texts(at: AppTest) -> str:
    html = getattr(at, "html", None)          # AppTest.html eski sürümlerde yok
    texts = [b.label for b in at.button] + [m.value for m in at.markdown]
    if html is not None:
        texts += [h.value for h in html]
    else:
        texts += [str(getattr(e, "proto", "")) for e in at.main if type(e).__name__ == "UnknownElement"]
    return " ".join(texts)


@pytest.mark.parametrize("page, marker", [
    ("views/canli_oyun.py", "Rakip tahtası"),
    ("views/ajana_karsi.py", "Ajanın tahtası"),
    ("views/ajan_yarisi.py", "Sonuna kadar"),
    ("views/kayit_izleme.py", "Başa"),
    ("views/sonuclar.py", "Ortalama atış sayısı"),
    ("views/hakkinda.py", "Ajan nasıl karar veriyor?"),
])
def test_every_page_renders_without_error(page, marker):
    at = _open(page)
    assert marker in _page_texts(at)


def _button(at: AppTest, label: str):
    return next(b for b in at.button if b.label == label)


def test_live_game_steps_and_finishes():
    at = _open("views/canli_oyun.py")
    _button(at, "1 atış").click().run()
    assert at.session_state.live.shots == 1
    _button(at, "Sonuna kadar").click().run()
    assert not at.exception
    assert at.session_state.live.done


def test_play_against_agent_click_fires_both_sides():
    at = _open("views/ajana_karsi.py")
    at.button(key="pvp-water-0-0").click().run()
    assert not at.exception
    game = at.session_state.pvp
    assert game["user_obs"].num_shots == 1
    assert game["agent_session"].shots == 1


def test_agent_duel_runs_to_the_end():
    at = _open("views/ajan_yarisi.py")
    _button(at, "Sonuna kadar").click().run()
    assert not at.exception
    assert at.session_state.duel.done
