"""Amiral Battı demo arayüzü (iskelet).

Çalıştırma (proje kök klasöründe):

    streamlit run app/streamlit_app.py

Sekmeler:
* Canlı oyun     : ajanı seçilen tahtada adım adım oynat, gemileri / CSP olasılıklarını göster
* Kayıt izleme   : kaydedilmiş bir oyunu (JSON) yükle ve adım adım izle
* Hakkında       : proje ve sembol açıklamaları
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from amiral_batti.agents import AGENT_DESCRIPTIONS, AGENT_FACTORIES, make_agent  # noqa: E402
from amiral_batti.agents.probabilistic import APPROX, METHOD_LABELS, ProbabilisticAgent  # noqa: E402
from amiral_batti.board import Board, ShotOutcome, cell_to_label  # noqa: E402
from amiral_batti.config import CONFIGS, get_config  # noqa: E402
from amiral_batti.game import GameSession  # noqa: E402
from amiral_batti.generator import generate_board  # noqa: E402
from amiral_batti.observation import CellState, Observation  # noqa: E402
from amiral_batti.probability import NoConsistentLayoutError, ProbabilityMap, probability_map  # noqa: E402
from amiral_batti.recording import GameRecord, GameReplayer  # noqa: E402

st.set_page_config(page_title="Amiral Battı Ajanı", page_icon="⚓", layout="wide")

COLORS = {
    CellState.UNKNOWN: "#dbe7f3",
    CellState.MISS: "#f0efec",
    CellState.HIT: "#eb6834",
    CellState.SUNK: "#b3261e",
}
SHIP_COLOR = "#7d8fa3"
# Olasılık haritası için sıralı mavi rampa (rapor grafikleriyle aynı).
BLUE_RAMP = ["#f4f8fd", "#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#2a78d6", "#1c5cab", "#104281", "#0d366b"]


def ramp_color(p: float) -> str:
    """0..0.75 aralığını açık maviden koyu maviye eşler (0.75 üstü en koyu ton)."""
    t = min(p / 0.75, 1.0) * (len(BLUE_RAMP) - 1)
    i = min(int(t), len(BLUE_RAMP) - 2)
    f = t - i
    a, b = BLUE_RAMP[i], BLUE_RAMP[i + 1]
    rgb = [round(int(a[k:k + 2], 16) * (1 - f) + int(b[k:k + 2], 16) * f) for k in (1, 3, 5)]
    return "#" + "".join(f"{v:02x}" for v in rgb)


# --------------------------------------------------------------------------- çizim
def board_html(obs: Observation, board: Board | None = None, pmap: ProbabilityMap | None = None,
               last=None) -> str:
    """Gözlemi renkli bir HTML tablosu olarak çizer."""
    size = obs.size
    best = set(pmap.most_likely_cells(exclude=obs.shot_cells)) if pmap else set()
    cell_px = 46 if size <= 6 else 40 if size <= 8 else 34
    rows = ["<tr><th></th>" + "".join(f"<th>{chr(65 + c)}</th>" for c in range(size)) + "</tr>"]
    for r in range(size):
        tds = [f"<th>{r + 1}</th>"]
        for c in range(size):
            cell = (r, c)
            state = obs.state_of(cell)
            color, text, fg = COLORS[state], "", "#1f2933"
            if state is CellState.MISS:
                text, fg = "•", "#898781"
            elif state is CellState.HIT:
                text, fg = "✕", "white"
            elif state is CellState.SUNK:
                text, fg = "✕", "white"
            elif pmap is not None:
                p = pmap.probability(cell)
                color = ramp_color(p)
                text = f"{p:.2f}"
                fg = "white" if p > 0.4 else "#1f2933"
            if state is CellState.UNKNOWN and board is not None and board.ship_at(cell) is not None:
                if pmap is None:
                    color = SHIP_COLOR
            border = "3px solid #111" if cell == last else ("3px dashed #0b6e4f" if cell in best else "1px solid #fcfcfb")
            tds.append(f"<td style='background:{color};color:{fg};border:{border}' "
                       f"title='{cell_to_label(cell)}'>{text}</td>")
        rows.append("<tr>" + "".join(tds) + "</tr>")
    # Tahta kendi açık zeminini taşır; Streamlit açık ya da koyu temada aynı görünür.
    style = (f"<style>.ab td,.ab th{{width:{cell_px}px;height:{cell_px}px;text-align:center;"
             f"font-family:monospace;font-size:{12 if size > 8 else 14}px;padding:0}}"
             ".ab th{color:#52514e;font-weight:600;background:#fcfcfb;border:none}"
             ".ab{border-collapse:collapse;background:#fcfcfb}"
             ".ab-wrap{display:inline-block;background:#fcfcfb;padding:8px;border-radius:8px}</style>")
    return style + "<div class='ab-wrap'><table class='ab'>" + "".join(rows) + "</table></div>"


@st.cache_data(show_spinner=False, max_entries=256)
def cached_probability_map(size: int, ship_lengths: tuple[int, ...], history_json: str):
    """Aynı gözlem için CSP'yi tekrar çözmemek amacıyla sonucu önbelleğe alır."""
    obs = Observation(size, ship_lengths)
    for item in json.loads(history_json):
        obs.apply(ShotOutcome.from_dict(item))
    return probability_map(obs)


def compute_pmap(obs: Observation) -> ProbabilityMap | None:
    history_json = json.dumps([o.to_dict() for o in obs.history])
    try:
        return cached_probability_map(obs.size, obs.ship_lengths, history_json)
    except NoConsistentLayoutError:
        return None


def legend() -> None:
    st.caption("Mavi: bilinmiyor · • ıskalama · turuncu ✕ isabet · kırmızı ✕ batan gemi · "
               "gri: gizli gemi · kalın çerçeve: son atış · kesikli yeşil: en olası hücre")


# --------------------------------------------------------------------------- yan menü
st.sidebar.title("⚓ Amiral Battı")
config_name = st.sidebar.selectbox("Tahta", list(CONFIGS), index=0,
                                   format_func=lambda n: f"{n}  (gemiler: {', '.join(map(str, CONFIGS[n].ship_lengths))})")
agent_name = st.sidebar.selectbox("Ajan", list(AGENT_FACTORIES), index=1,
                                  format_func=lambda n: AGENT_DESCRIPTIONS.get(n, n))
board_seed = st.sidebar.text_input("Tahta tohumu", value="0", help="Aynı tohum her zaman aynı tahtayı üretir.")
agent_seed = st.sidebar.text_input("Ajan tohumu", value="0")


def new_game() -> None:
    config = get_config(config_name)
    board = generate_board(config, seed=board_seed)
    st.session_state.game = GameSession(make_agent(agent_name), board, agent_seed=agent_seed)
    st.session_state.game_meta = {"config": config_name, "board_seed": board_seed}


if st.sidebar.button("Yeni oyun", type="primary", use_container_width=True) or "game" not in st.session_state:
    new_game()

show_ships = st.sidebar.checkbox("Gemileri göster", value=False)
show_probs = st.sidebar.checkbox("CSP olasılık haritası", value=False,
                                 help="Gözlemlerle tutarlı bütün yerleşimleri geri izlemeli CSP çözücüyle "
                                      "bulur ve her hücrenin gemi olasılığını gösterir. 8x8 ve 10x10'da "
                                      "yalnızca olasılıksal ajanla açılır.")

session: GameSession = st.session_state.game
meta = st.session_state.game_meta

tab_live, tab_replay, tab_about = st.tabs(["Canlı oyun", "Kayıt izleme", "Hakkında"])

# --------------------------------------------------------------------------- canlı oyun
with tab_live:
    st.subheader(f"{meta['config']} tahta · {AGENT_DESCRIPTIONS.get(session.agent.name, session.agent.name)}")
    c1, c2, c3, c4 = st.columns(4)
    step_one = c1.button("1 atış", disabled=session.done, use_container_width=True)
    step_ten = c2.button("10 atış", disabled=session.done, use_container_width=True)
    step_all = c3.button("Sonuna kadar", disabled=session.done, use_container_width=True)
    if c4.button("Yeniden başlat", use_container_width=True):
        new_game()
        session = st.session_state.game

    steps = 1 if step_one else 10 if step_ten else 10_000 if step_all else 0
    for _ in range(steps):
        if session.done:
            break
        session.step()

    obs = session.observation
    last = obs.history[-1].cell if obs.history else None
    pmap = None
    pmap_method = None
    if show_probs and not session.done:
        if obs.size <= 6:
            with st.spinner("CSP çözülüyor..."):
                pmap = compute_pmap(obs)
        elif isinstance(session.agent, ProbabilisticAgent):
            # Büyük tahtada olasılıksal ajanın kendi hesabı: yerleşim sayısı küçükse tam sayım,
            # değilse yaklaşık yöntem (bağımsız gemi yoğunluğu).
            with st.spinner("Olasılık haritası hesaplanıyor..."):
                pmap_method, pmap = session.agent.compute_map(obs.copy())
        else:
            st.info("8x8 ve 10x10'da harita yalnızca olasılıksal ajanla gösterilir (tam sayım çok büyük). "
                    "Monte Carlo örnekleme 10. haftada eklenecek.")

    left, right = st.columns([3, 2])
    with left:
        st.markdown(board_html(obs, session.board if show_ships else None, pmap, last), unsafe_allow_html=True)
        legend()
        if pmap is not None:
            best = pmap.most_likely_cells(exclude=obs.shot_cells)
            if pmap_method == APPROX:
                st.caption(f"Yöntem: {METHOD_LABELS[APPROX]} — değerler göreli ağırlıktır · en olası hücre: "
                           f"**{', '.join(cell_to_label(c) for c in best)}**")
            else:
                st.caption(f"Tutarlı yerleşim sayısı: **{pmap.total:,}** · en olası hücre: "
                           f"**{', '.join(cell_to_label(c) for c in best)}** (P = {pmap.probability(best[0]):.3f})")
    with right:
        m1, m2, m3 = st.columns(3)
        m1.metric("Atış", session.shots)
        m2.metric("İsabet", len(obs.hits))
        m3.metric("Batan gemi", f"{len(obs.sunk_ships)}/{len(obs.ship_lengths)}")
        if hasattr(session.agent, "mode") and not session.done:
            st.write(f"Ajan modu: **{session.agent.mode}**")
        if session.done:
            st.success(f"Bütün gemiler {session.shots} atışta batırıldı.")
            record = GameRecord.from_session(session, board_seed=meta["board_seed"], config=meta["config"])
            st.download_button("Oyun kaydını indir (JSON)", record.to_json(),
                               file_name=f"{meta['config']}_{session.agent.name}_tohum{meta['board_seed']}.json",
                               mime="application/json")
        history = [{"#": i + 1, "Hücre": o.label, "Sonuç": o.result.label_tr,
                    "Batan": o.sunk_ship.label if o.sunk_ship else ""}
                   for i, o in enumerate(obs.history)]
        st.dataframe(list(reversed(history))[:15], hide_index=True, use_container_width=True)

# --------------------------------------------------------------------------- kayıt izleme
with tab_replay:
    st.subheader("Kaydedilmiş oyunu izle")
    uploaded = st.file_uploader("Oyun kaydı (JSON)", type=["json"])
    if uploaded is not None:
        try:
            replayer = GameReplayer(GameRecord.from_json(uploaded.getvalue().decode("utf-8")))
        except (ValueError, KeyError) as error:
            st.error(f"Kayıt okunamadı: {error}")
        else:
            record = replayer.record
            st.write(f"Ajan: **{record.agent}** · tahta: **{record.board_size}x{record.board_size}** · "
                     f"atış: **{len(replayer)}** · tahta tohumu: `{record.board_seed}`")
            step = st.slider("Adım", 0, len(replayer), len(replayer))
            outcome = replayer.outcome_at(step)
            st.write("Başlangıç" if outcome is None else f"{step}. atış: **{outcome.describe()}**")
            reveal = st.checkbox("Gemileri göster ", value=True)
            st.markdown(board_html(replayer.observation_at(step), replayer.board if reveal else None,
                                   last=outcome.cell if outcome else None), unsafe_allow_html=True)
            legend()
    else:
        st.caption("Kayıt dosyaları `python -m amiral_batti play --record ...`, deney betiği "
                   "(`results/sample_games/`) ya da Canlı oyun sekmesindeki indirme düğmesiyle üretilir.")

# --------------------------------------------------------------------------- hakkında
with tab_about:
    st.markdown("""
**Amiral Battı: Olasılıksal Gemi Bulma Ajanı** — Yapay Zekâ dersi, Grup 2.

Ajan, her atıştan sonra gözlemlerle (ıskalama, isabet, batan gemi) çelişmeyen bütün gemi
yerleşimlerini kısıt tatmini (CSP) ile bulur ve her hücrenin gemi içerme olasılığını hesaplar.
**Olasılıksal ajan** her turda bu haritayı hesaplar ve ateş edilmemiş hücreler arasında en olası
olana ateş eder; hunt ve target modları ayrıca yazılmamıştır, haritadan kendiliğinden çıkar.
6x6'da her tur tam sayımla karar verir (1.000 oyunda ortalama 18,0 atış; en güçlü baseline 20,2).
8x8 ve 10x10'da tutarlı yerleşim çok fazlayken geçici olarak yaklaşık yönteme (bağımsız gemi
yoğunluğu) düşer; 10. haftada bunun yerini Monte Carlo örnekleme alacaktır.

| Tahta | Gemiler |
|---|---|
| 6x6 | 3, 2, 2 |
| 8x8 | 4, 3, 3, 2 |
| 10x10 | 5, 4, 3, 3, 2 |
""")
