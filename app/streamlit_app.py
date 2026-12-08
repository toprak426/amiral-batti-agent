"""Amiral Battı demo arayüzü.

Sorumlu: **Toprak Gürsoy** — 8. hafta: iskelet · 9. hafta: tahta, atış ve batan gemilerin
görselleştirilmesi, ajanların bağlanması · 10. hafta: olasılık ısı haritası ve kullanıcının ajana karşı
oynadığı mod · 11. hafta: hamlelerin adım adım izlenmesi, ajan ve tahta seçenekleri · 12. hafta:
arayüzün yeniden tasarımı (sayfalar, SVG tahta, sonuç panosu, zor rakip seçeneği).
"Ajan yarışı" sayfası Recep Eray Genç'in ikili karşılaştırma (maç) modunu gösterir.

Çalıştırma (proje kök klasöründe):

    streamlit run app/streamlit_app.py

Sayfalar (üst menü):
* Canlı oyun     : ajanı seçilen tahtada adım adım ya da animasyonla oynat; ısı haritası, karar kartı
* Ajana karşı    : siz ve ajan sırayla birbirinizin tahtasına ateş edersiniz
* Ajan yarışı    : iki ajan ayrı tahtalarda sırayla oynar, önce bitiren kazanır
* Kayıt izleme   : örnek ya da yüklenen bir oyun kaydını adım adım izle
* Sonuçlar       : ana deney ve zor rakip deneyinin özeti (sunum için)
* Hakkında       : yöntem, tahtalar, ekip
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from amiral_batti.generator import PLACEMENT_LABELS  # noqa: E402

from app.ui.components import hero  # noqa: E402
from app.ui.state import AGENT_SHORT, board_label, sidebar  # noqa: E402
from app.ui.theme import CSS  # noqa: E402

st.set_page_config(page_title="Amiral Battı Ajanı", page_icon="⚓", layout="wide",
                   initial_sidebar_state="expanded")
st.html(CSS)

settings = sidebar()

pages = [
    st.Page("views/canli_oyun.py", title="Canlı oyun", icon=":material/play_circle:", default=True),
    st.Page("views/ajana_karsi.py", title="Ajana karşı", icon=":material/sports_esports:"),
    st.Page("views/ajan_yarisi.py", title="Ajan yarışı", icon=":material/compare_arrows:"),
    st.Page("views/kayit_izleme.py", title="Kayıt izleme", icon=":material/history:"),
    st.Page("views/sonuclar.py", title="Sonuçlar", icon=":material/bar_chart:"),
    st.Page("views/hakkinda.py", title="Hakkında", icon=":material/info:"),
]
page = st.navigation(pages, position="top")

chips = [board_label(settings.config_name), AGENT_SHORT.get(settings.agent_name, settings.agent_name),
         PLACEMENT_LABELS[settings.placement] + " yerleşim"]
st.markdown(hero(chips), unsafe_allow_html=True)
page.run()
