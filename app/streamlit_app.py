"""Amiral Battı demo arayüzü.

Sorumlu: **Toprak Gürsoy** — 8. hafta: iskelet · 9. hafta: tahta, atış ve batan gemilerin
görselleştirilmesi, ajanların bağlanması · 10. hafta: olasılık ısı haritası ve kullanıcının ajana karşı
oynadığı mod · 11. hafta: hamlelerin adım adım izlenmesi, ajan ve tahta seçenekleri.
"İki ajan yarışı" sekmesi Recep Eray Genç'in ikili karşılaştırma (maç) modunu gösterir.

Çalıştırma (proje kök klasöründe):

    streamlit run app/streamlit_app.py

Sekmeler:
* Canlı oyun        : ajanı seçilen tahtada adım adım oynat; gemileri ve olasılık ısı haritasını göster
* Ajana karşı oyna  : siz ve ajan sırayla birbirinizin tahtasına ateş edersiniz
* İki ajan yarışı   : iki ajan ayrı tahtalarda sırayla oynar, önce bitiren kazanır
* Kayıt izleme      : kaydedilmiş bir oyunu (JSON) yükle ve adım adım izle
* Hakkında          : proje ve sembol açıklamaları
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from amiral_batti.agents import AGENT_DESCRIPTIONS, AGENT_FACTORIES, ProbabilisticAgent, make_agent  # noqa: E402
from amiral_batti.agents.probabilistic import APPROX, EXACT, METHOD_LABELS  # noqa: E402
from amiral_batti.board import Board, ShotOutcome, cell_to_label  # noqa: E402
from amiral_batti.config import CONFIGS, get_config  # noqa: E402
from amiral_batti.game import GameSession  # noqa: E402
from amiral_batti.generator import generate_board  # noqa: E402
from amiral_batti.match import Match  # noqa: E402
from amiral_batti.observation import CellState, Observation  # noqa: E402
from amiral_batti.probability import NoConsistentLayoutError, ProbabilityMap  # noqa: E402
from amiral_batti.recording import GameRecord, GameReplayer  # noqa: E402
from amiral_batti.utils import fmt_int  # noqa: E402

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
BUTTON_SYMBOLS = {CellState.UNKNOWN: "·", CellState.MISS: "○", CellState.HIT: "✕", CellState.SUNK: "■"}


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
            elif state in (CellState.HIT, CellState.SUNK):
                text, fg = "✕", "white"
            elif pmap is not None:
                p = min(pmap.probability(cell), 1.0)
                color = ramp_color(p)
                text = f"{p:.2f}"
                fg = "white" if p > 0.4 else "#1f2933"
            if state is CellState.UNKNOWN and board is not None and board.ship_at(cell) is not None and pmap is None:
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
def cached_heat_map(size: int, ship_lengths: tuple[int, ...], history_json: str):
    """Isı haritası: küçük durumda tam sayım, büyük durumda sabit tohumlu Monte Carlo (2.000 örnek).

    Boş tahtada ajanın önbellekteki haritası gösterilir (6x6'da tam sayım, büyük tahtada 50.000
    örnek); böylece haritadaki en olası hücre ajanın ilk atışta kullandığı haritayla aynıdır.
    """
    obs = Observation(size, ship_lengths)
    for item in json.loads(history_json):
        obs.apply(ShotOutcome.from_dict(item))
    return ProbabilisticAgent(seed="isi-haritasi", n_samples=2000).compute_map(obs)


def heat_map(obs: Observation) -> tuple[str | None, ProbabilityMap | None]:
    history_json = json.dumps([o.to_dict() for o in obs.history])
    try:
        return cached_heat_map(obs.size, obs.ship_lengths, history_json)
    except NoConsistentLayoutError:
        return None, None


def heat_caption(method: str | None, pmap: ProbabilityMap, obs: Observation) -> None:
    best = pmap.most_likely_cells(exclude=obs.shot_cells)
    labels = ", ".join(cell_to_label(c) for c in best[:4])
    # Binlik ayırıcı yalnızca sayıya uygulanır; hücre listesindeki virgüller ("E4, D5") korunur.
    if method == EXACT:
        st.caption(f"Tam sayım: **{fmt_int(pmap.total)}** tutarlı yerleşim · en olası: **{labels}** "
                   f"(P = {pmap.probability(best[0]):.3f})")
    elif method == APPROX:
        st.caption(f"Yöntem: {METHOD_LABELS[APPROX]} (değerler göreli) · en olası: **{labels}**")
    else:
        st.caption(f"Monte Carlo: **{fmt_int(pmap.total)}** düzgün örnek · en olası: **{labels}** "
                   f"(P ≈ {pmap.probability(best[0]):.2f})")


def legend() -> None:
    st.caption("Mavi: bilinmiyor · • ıskalama · turuncu ✕ isabet · kırmızı ✕ batan gemi · "
               "gri: gizli gemi · kalın çerçeve: son atış · kesikli yeşil: en olası hücre")


def compact_buttons() -> None:
    st.markdown("<style>div[data-testid='stHorizontalBlock'] div[data-testid='stButton'] button"
                "{padding:0;min-height:2.1rem;font-family:monospace}</style>", unsafe_allow_html=True)


# --------------------------------------------------------------------------- yan menü
st.sidebar.title("⚓ Amiral Battı")
config_name = st.sidebar.selectbox("Tahta", list(CONFIGS), index=0,
                                   format_func=lambda n: f"{n}  (gemiler: {', '.join(map(str, CONFIGS[n].ship_lengths))})")
agent_name = st.sidebar.selectbox("Ajan", list(AGENT_FACTORIES), index=list(AGENT_FACTORIES).index("probabilistic"),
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
show_probs = st.sidebar.checkbox("Olasılık ısı haritası", value=False,
                                 help="Gözlemlerle tutarlı yerleşimlerden her hücrenin gemi olasılığı. "
                                      "Küçük durumda tam sayım (CSP), büyük tahtada Monte Carlo örnekleme.")

session: GameSession = st.session_state.game
meta = st.session_state.game_meta

tab_live, tab_pvp, tab_duel, tab_replay, tab_about = st.tabs(
    ["Canlı oyun", "Ajana karşı oyna", "İki ajan yarışı", "Kayıt izleme", "Hakkında"])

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
    with st.spinner("Ajan düşünüyor..."):
        for _ in range(steps):
            if session.done:
                break
            session.step()

    obs = session.observation
    last = obs.history[-1].cell if obs.history else None
    method, pmap = (None, None)
    if show_probs and not session.done:
        with st.spinner("Olasılık haritası hesaplanıyor..."):
            method, pmap = heat_map(obs)

    left, right = st.columns([3, 2])
    with left:
        st.markdown(board_html(obs, session.board if show_ships else None, pmap, last), unsafe_allow_html=True)
        legend()
        if pmap is not None:
            heat_caption(method, pmap, obs)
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

# --------------------------------------------------------------------------- ajana karşı oyna
def new_pvp() -> None:
    config = get_config(config_name)
    user_fleet = generate_board(config, seed=f"kullanici:{board_seed}")   # ajanın ateş ettiği tahta
    agent_fleet = generate_board(config, seed=f"ajan:{board_seed}")       # sizin ateş ettiğiniz tahta
    st.session_state.pvp = {
        "config": config_name,
        "agent_fleet": agent_fleet,
        "user_obs": Observation.for_board(agent_fleet),
        "agent_session": GameSession(make_agent(agent_name), user_fleet, agent_seed=agent_seed),
        "winner": None,
        "log": [],
    }


def pvp_fire(row: int, col: int) -> None:
    game = st.session_state.pvp
    if game["winner"] or game["user_obs"].is_shot((row, col)):
        return
    outcome = game["agent_fleet"].fire((row, col))
    game["user_obs"].apply(outcome)
    game["log"].append(f"Siz → {outcome.describe()}")
    if game["agent_fleet"].all_sunk:
        game["winner"] = "user"
        return
    agent_outcome = game["agent_session"].step()
    game["log"].append(f"Ajan → {agent_outcome.describe()}")
    if game["agent_session"].done:
        game["winner"] = "agent"


with tab_pvp:
    st.subheader("Ajana karşı oyna")
    st.caption("Sırayla ateş edersiniz: siz ajanın gizli tahtasına (soldaki düğmeler), ajan sizin tahtanıza. "
               "Bütün gemileri önce batıran kazanır. Tahta ve ajan soldaki menüden seçilir.")
    if "pvp" not in st.session_state or st.session_state.pvp["config"] != config_name:
        new_pvp()
    p1, p2, _ = st.columns([1, 2, 2])
    if p1.button("Yeni oyun ", use_container_width=True):
        new_pvp()
    show_agent_map = p2.toggle("Ajanın haritası", value=False,
                               help="Olasılıksal ajanın sizin tahtanız için hesapladığı son olasılık haritası.")
    game = st.session_state.pvp
    user_obs: Observation = game["user_obs"]
    agent_session: GameSession = game["agent_session"]
    if game["winner"] == "user":
        st.success(f"Kazandınız! {user_obs.num_shots} atışta bütün gemileri batırdınız "
                   f"(ajan {agent_session.shots} atış yaptı).")
    elif game["winner"] == "agent":
        st.error(f"Ajan kazandı: {agent_session.shots} atışta bütün gemilerinizi batırdı "
                 f"(siz {user_obs.num_shots} atış yaptınız).")

    compact_buttons()
    left, right = st.columns(2)
    with left:
        st.markdown(f"**Ajanın tahtası** · atış {user_obs.num_shots} · batan "
                    f"{len(user_obs.sunk_ships)}/{len(user_obs.ship_lengths)}")
        size = user_obs.size
        for r in range(size):
            cols = st.columns(size + 1)
            cols[0].markdown(f"<div style='text-align:right;padding-top:6px'>{r + 1}</div>", unsafe_allow_html=True)
            for c in range(size):
                state = user_obs.state_of((r, c))
                if game["winner"] and state is CellState.UNKNOWN and game["agent_fleet"].ship_at((r, c)):
                    label = "▫"   # oyun bitince gizli gemiler gösterilir
                else:
                    label = BUTTON_SYMBOLS[state]
                cols[c + 1].button(label, key=f"pvp_{r}_{c}", on_click=pvp_fire, args=(r, c),
                                   disabled=bool(game["winner"]) or state is not CellState.UNKNOWN,
                                   help=cell_to_label((r, c)), use_container_width=True)
        st.caption("· ateş edilmedi · ○ ıskalama · ✕ isabet · ■ batan gemi · ▫ (oyun sonu) bulunamayan gemi")
    with right:
        st.markdown(f"**Sizin tahtanız** · ajan: {AGENT_DESCRIPTIONS.get(agent_session.agent.name)} · "
                    f"atış {agent_session.shots}")
        agent_map = getattr(agent_session.agent, "last_map", None) if show_agent_map else None
        last_cell = agent_session.history[-1].cell if agent_session.history else None
        st.markdown(board_html(agent_session.observation, agent_session.board, agent_map, last_cell),
                    unsafe_allow_html=True)
        if show_agent_map and agent_map is None:
            st.caption("Bu ajan olasılık haritası kullanmıyor ya da henüz atış yapmadı.")
        st.dataframe([{"Hamle": line} for line in reversed(game["log"][-12:])], hide_index=True,
                     use_container_width=True)

# --------------------------------------------------------------------------- iki ajan yarışı
with tab_duel:
    st.subheader("İki ajan yarışı (ikili karşılaştırma)")
    st.caption("İki ajan ayrı tahtalarda sırayla birer atış yapar; bütün gemileri önce batıran kazanır. "
               "İlk atışı A yapar. Deneylerdeki kazanma oranı bu kuralla, rövanşlı maçlarla hesaplanır.")
    names = list(AGENT_FACTORIES)
    d1, d2, d3 = st.columns(3)
    duel_a = d1.selectbox("A ajanı", names, index=names.index("probabilistic"),
                          format_func=lambda n: AGENT_DESCRIPTIONS.get(n, n), key="duel_a")
    duel_b = d2.selectbox("B ajanı", names, index=names.index("hunt_target_plus"),
                          format_func=lambda n: AGENT_DESCRIPTIONS.get(n, n), key="duel_b")
    duel_seed = d3.text_input("Maç tohumu", value="0", key="duel_seed")

    def new_duel() -> None:
        config = get_config(config_name)
        st.session_state.duel = Match(make_agent(duel_a), make_agent(duel_b),
                                      generate_board(config, seed=f"mac:{duel_seed}:A"),
                                      generate_board(config, seed=f"mac:{duel_seed}:B"),
                                      seed_a=f"mac:{duel_seed}:A", seed_b=f"mac:{duel_seed}:B")
        st.session_state.duel_key = (config_name, duel_a, duel_b, duel_seed)

    if "duel" not in st.session_state or st.session_state.duel_key != (config_name, duel_a, duel_b, duel_seed):
        new_duel()
    match: Match = st.session_state.duel
    b1, b2, b3, b4 = st.columns(4)
    turns = (1 if b1.button("1 tur", disabled=match.done, use_container_width=True) else
             20 if b2.button("10 tur", disabled=match.done, use_container_width=True) else
             100_000 if b3.button("Sonuna kadar ", disabled=match.done, use_container_width=True) else 0)
    if b4.button("Yeni maç", use_container_width=True):
        new_duel()
        match = st.session_state.duel
    with st.spinner("Ajanlar oynuyor..."):
        for _ in range(turns):
            if match.done:
                break
            match.step()
    duel_ships = st.toggle("Gemileri göster ", value=True, key="duel_ships")
    if match.done:
        result = match.result()
        st.success(f"Kazanan: **{result.winner} — {AGENT_DESCRIPTIONS.get(result.winner_name)}** "
                   f"({result.shots_a} – {result.shots_b} atış)")
    left, right = st.columns(2)
    for column, player, name in ((left, "A", duel_a), (right, "B", duel_b)):
        s = match.sessions[player]
        with column:
            turn = " · sıra bunda" if not match.done and match.turn == player else ""
            st.markdown(f"**{player}: {AGENT_DESCRIPTIONS.get(name)}** · atış {s.shots} · batan "
                        f"{len(s.observation.sunk_ships)}/{len(s.observation.ship_lengths)}{turn}")
            last_cell = s.history[-1].cell if s.history else None
            st.markdown(board_html(s.observation, s.board if duel_ships else None, last=last_cell),
                        unsafe_allow_html=True)
    legend()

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
            reveal = st.checkbox("Gemileri göster  ", value=True)
            replay_probs = st.checkbox("O andaki olasılık haritası", value=False)
            replay_obs = replayer.observation_at(step)
            replay_method, replay_map = heat_map(replay_obs) if replay_probs and not replay_obs.done else (None, None)
            st.markdown(board_html(replay_obs, replayer.board if reveal else None, replay_map,
                                   last=outcome.cell if outcome else None), unsafe_allow_html=True)
            legend()
            if replay_map is not None:
                heat_caption(replay_method, replay_map, replay_obs)
    else:
        st.caption("Kayıt dosyaları `python -m amiral_batti play --record ...`, deney betiği "
                   "(`results/sample_games/`) ya da Canlı oyun sekmesindeki indirme düğmesiyle üretilir.")

# --------------------------------------------------------------------------- hakkında
with tab_about:
    st.markdown("""
**Amiral Battı: Olasılıksal Gemi Bulma Ajanı** — Yapay Zekâ dersi, Grup 2.

Ajan, her atıştan sonra gözlemlerle (ıskalama, isabet, batan gemi) çelişmeyen gemi yerleşimlerini
kısıt tatmini (CSP) ile çıkarır ve her hücrenin gemi içerme olasılığını hesaplar. Yerleşim sayısı
küçükken hepsini sayar (tam sayım); 8x8 ve 10x10'da oyunun başında olduğu gibi çok büyükken
gözlemlerle tutarlı yerleşimlerden **düzgün dağılımlı Monte Carlo örnekleri** kullanır. Ateş edilmemiş
hücreler arasında en olası olana ateş eder; hunt ve target modları ayrıca yazılmamıştır.

**Oracle (üst sınır)** aynı yöntemle arar ama bir gemiye ilk isabette geminin yeri ona açıklanır.
Sonuçlar: `results/main_summary.md`.

| Tahta | Gemiler |
|---|---|
| 6x6 | 3, 2, 2 |
| 8x8 | 4, 3, 3, 2 |
| 10x10 | 5, 4, 3, 3, 2 |
""")
