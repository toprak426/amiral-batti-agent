# Yazılım mimarisi, geliştirme ortamı ve kullanım

> Sorumlu: **Toprak Gürsoy** — 1. hafta: geliştirme ortamı ve oyun ortamının temeli ·
> 2. hafta: ortak ajan yapısı, oyun döngüsü ve testler · 3. hafta: kayıt / tekrar oynatma ve Streamlit iskeleti

## 1. Geliştirme ortamı

- **Python 3.10+** (geliştirme Python 3.13 ile yapıldı).
- Çekirdek paket `amiral_batti` **yalnızca standart kütüphaneyi** kullanır; kurulumu kolaydır ve
  hızlıdır. `pytest` testler, `matplotlib` grafikler, `streamlit` demo içindir.

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows   (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python -m pytest                  # 147 test, ~10 sn
```

## 2. Modüller

```
amiral_batti/
├── config.py        GameConfig: 6x6 (3,2,2) · 8x8 (4,3,3,2) · 10x10 (5,4,3,3,2)
├── board.py         Cell, Placement, Board.fire(), ShotResult, ShotOutcome, A1 gösterimi
├── observation.py   Observation: ajanın gördüğü kısmi gözlem (ıskalama/isabet/batan)
├── game.py          GameSession (adım adım) ve play_game (sonuna kadar), süre ölçümü
├── generator.py     Düzgün dağılımlı, tohumlu rastgele tahta üretimi
├── agents/
│   ├── base.py         Agent: reset / select_shot / update
│   ├── random_agent.py RandomAgent
│   ├── hunt_target.py  HuntTargetAgent (klasik, parity, batan gemi bilgisi)
│   └── probabilistic.py ProbabilisticAgent: CSP + hücre olasılığı, en olası hücreye ateş
├── csp/
│   ├── model.py        BattleshipCSP: değişkenler, alanlar, K1–K6
│   └── solver.py       BacktrackingSolver: bütün çözümler / sayım
├── probability.py   cell_probabilities, ProbabilityMap, most_likely_cell
├── recording.py     GameRecord (JSON) ve GameReplayer
├── experiment.py    run_experiment, özetler, kazanma oranı, CSV
├── render.py        Terminalde tahta çizimi
└── cli.py           python -m amiral_batti play | replay | csp
```

**Bilgi akışı (bir tur):**

```
             select_shot(gözlem)                 fire(hücre)
   Agent  ───────────────────────►  GameSession ─────────────►  Board (gizli tahta)
     ▲                                   │                          │
     │  update(sonuç, gözlem)            │  gözlem.apply(sonuç)     │ ShotOutcome
     └───────────────────────────────────┴──────────────────────────┘
```

Ajan **hiçbir zaman** `Board`'a erişmez; yalnızca `Observation` görür. Bu, kısmi gözlemlenebilirliği
kodda garanti eder ve hile yapan bir ajanı (oracle hariç) imkânsız kılar.

## 3. Ortak ajan yapısı

```python
from amiral_batti.agents.base import Agent

class BenimAjanim(Agent):
    name = "benim_ajanim"

    def reset(self, observation, seed=None):      # isteğe bağlı: oyun içi durumu sıfırla
        super().reset(observation, seed)

    def select_shot(self, observation):          # zorunlu: ateş edilmemiş bir hücre döndür
        return observation.unshot_cells()[0]

    def update(self, outcome, observation):      # isteğe bağlı: sonucu öğren
        pass
```

Ajanı `agents/__init__.py` içindeki `AGENT_FACTORIES` sözlüğüne eklemek; CLI'da, Streamlit'te
ve deney betiğinde kullanılabilir hâle getirir. Oyun döngüsü ajanın geçersiz hamlelerini
(aynı hücreye ikinci atış, tahta dışı, yanlış tür) `InvalidShotError` ile yakalar.

`Observation` üzerinden erişilebilenler: `size`, `ship_lengths`, `misses`, `hits`, `sunk_ships`,
`sunk_cells`, `active_hits`, `remaining_ship_lengths`, `history`, `is_shot(h)`, `unshot_cells()`,
`state_of(h)`.

## 4. Testler (ortamın kurallara uygunluğu)

| Dosya | Ne doğrulanıyor |
|---|---|
| `test_board.py` | Koordinatlar, yerleşim sayıları, çakışma/sığma, ıskalama-isabet-battı, tekrar atış |
| `test_generator.py` | Kurallara uygunluk, aynı tohum = aynı tahta, düzgün dağılım (istatistiksel) |
| `test_game.py` | Oyun döngüsü, gözlem güncellemesi, geçersiz hamlelerin reddi, oyunun bitmesi |
| `test_agents.py` | Her baseline her tahtada 200 oyun hatasız; hunt-target davranışı; tekrarlanabilirlik |
| `test_csp.py` | Çözücü = kaba kuvvet; gerçek yerleşim her zaman çözümlerde; simetri kırma |
| `test_probability.py` | Elle hesaplanan örnekler; olasılık toplamı; özel durumlar |
| `test_probabilistic.py` | Olasılıksal ajan: her atış en olası hücre; isabetten sonra komşu; önbellek; büyük tahtada yaklaşık yönteme geçiş; 6×6'da en güçlü baseline'dan iyi |
| `test_recording.py` | JSON gidiş-dönüş, tekrar oynatma, bozuk kaydın yakalanması |
| `test_experiment.py` | Tekrarlanabilir eşleştirilmiş deney, kazanma oranı, özetler |

## 5. Oyun kaydı ve tekrar oynatma

Kayıt formatı okunabilir JSON'dur (örnekler: `results/sample_games/`):

```json
{
  "format": "amiral-batti-kayit",
  "version": 1,
  "config": "6x6",
  "board_size": 6,
  "ship_lengths": [3, 2, 2],
  "ships": [{"start": "D4", "length": 3, "orientation": "V"}, ...],
  "agent": "hunt_target",
  "agent_seed": "2026:6x6:0:hunt_target",
  "board_seed": "2026:6x6:0",
  "num_shots": 21,
  "shots": [{"cell": "B5", "result": "miss", "sunk": null, "time_ms": 0.0012}, ...]
}
```

`GameReplayer` kaydı gerçek gemi yerleşimiyle yeniden oynatır, her atış sonucunun kayıtla aynı
olduğunu doğrular ve her adımdaki gözlemi verir.

```bash
python -m amiral_batti play --config 6x6 --agent hunt_target --board-seed 7 --record kayit.json
python -m amiral_batti replay kayit.json --step 10          # 10. atıştaki durum
python -m amiral_batti replay kayit.json --all              # bütün adımlar
python -m amiral_batti replay results/sample_games/10x10_hunt_target_plus_oyun0000.json
```

## 6. Streamlit demo arayüzü

```bash
streamlit run app/streamlit_app.py
```

- **Canlı oyun:** tahta boyutu, ajan ve tohum seçilir; "1 atış / 10 atış / Sonuna kadar" ile
  oynatılır. "Gemileri göster" gizli gemileri açar. **"CSP olasılık haritası"** (6×6) her adımda
  gözlemlerle tutarlı bütün yerleşimleri bulup hücre olasılıklarını ve en olası hücreyi gösterir.
  8×8 ve 10×10'da harita yalnızca olasılıksal ajanla açılır; ajanın kendi hesabı gösterilir
  (tam sayım ya da yaklaşık). Olasılıksal ajan seçiliyken "Ajan modu" satırı son kararda
  kullanılan yöntemi ve yerleşim sayısını gösterir. Oyun bitince kayıt JSON olarak indirilebilir.
- **Kayıt izleme:** bir JSON kaydı yüklenir, kaydırıcıyla adım adım izlenir.
- Sonraki haftalarda: oracle seçeneği, iki ajanı yan yana yarıştırma.
