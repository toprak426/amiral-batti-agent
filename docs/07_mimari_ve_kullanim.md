# Yazılım mimarisi, geliştirme ortamı ve kullanım

> Sorumlu: **Toprak Gürsoy** — 6. hafta: geliştirme ortamı ve oyun ortamının temeli ·
> 7. hafta: ortak ajan yapısı, oyun döngüsü ve testler · 8. hafta: kayıt / tekrar oynatma ve Streamlit iskeleti ·
> 9. hafta: demoda tahta, atış ve batan gemilerin görselleştirilmesi, ajanların bağlanması ·
> 10. hafta: olasılık ısı haritası, kullanıcının ajana karşı oynadığı mod · 11. hafta: hamlelerin adım
> adım izlenmesi, ajan ve tahta seçenekleri (§6)

## 1. Geliştirme ortamı

- **Python 3.10+** (geliştirme Python 3.13 ile yapıldı).
- Çekirdek paket `amiral_batti` **yalnızca standart kütüphaneyi** kullanır; kurulumu kolaydır ve
  hızlıdır. `pytest` testler, `matplotlib` grafikler, `streamlit` demo içindir.

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows   (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python -m pytest                  # 191 test, ~2–3 dk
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
│   ├── probabilistic.py ProbabilisticAgent: tam sayım / Monte Carlo ile en olası hücreye ateş
│   ├── oracle.py       OracleAgent: üst sınır (ilk isabette gemi açıklanır)
│   └── density.py      DensityAgent: DataGenetics olasılık yoğunluğu (yalnızca karşılaştırma için)
├── csp/
│   ├── model.py        BattleshipCSP: değişkenler, alanlar, K1–K6
│   └── solver.py       BacktrackingSolver: bütün çözümler / sayım
├── sampling.py      ConsistentLayoutSampler: tutarlı yerleşimlerden düzgün Monte Carlo örnekleri
├── probability.py   cell_probabilities, ProbabilityMap, most_likely_cell
├── match.py         İkili karşılaştırma: iki ajan ayrı tahtalarda sırayla oynar (Match, kazanma oranı)
├── recording.py     GameRecord (JSON) ve GameReplayer
├── experiment.py    run_experiment / run_experiment_parallel, özetler, kazanma oranı, CSV
├── render.py        Terminalde tahta çizimi
└── cli.py           python -m amiral_batti play | replay | csp | match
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
kodda garanti eder ve hile yapan bir ajanı imkânsız kılar. **Tek istisna oracle'dır**
(`uses_oracle = True`): bir gemiye ilk isabette `GameSession.step` geminin yerini
`agent.reveal(gemi)` ile bildirir. Bu istisna bilerek ve yalnızca üst sınırı ölçmek için vardır;
testler diğer ajanlara hiçbir zaman bilgi verilmediğini de sınar.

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
| `test_agents.py` | Her baseline her tahtada 200 oyun hatasız; hunt-target davranışı; tekrarlanabilirlik; DataGenetics ajanı her kararı yoğunlukla verir |
| `test_csp.py` | Çözücü = kaba kuvvet; gerçek yerleşim her zaman çözümlerde; simetri kırma |
| `test_probability.py` | Elle hesaplanan örnekler; olasılık toplamı; özel durumlar |
| `test_probabilistic.py` | Olasılıksal ajan: her atış en olası hücre; isabetten sonra komşu; önbellek; büyük tahtada Monte Carlo + tam sayım; Monte Carlo kapalıyken yaklaşık yöntem; 6×6'da en güçlü baseline'dan iyi |
| `test_sampling.py` | Örnekleyici: her örnek tutarlı; düzgün dağılım (isabet kapsamalı örnekleme, kapsama sınırının her değeri dahil); çok isabetli gerçek bir durumda kabul oranı; 6×6'da tam sonuca yakınlık |
| `test_oracle_match.py` | Oracle hedeflemede hiç ıskalamaz ve olasılıksal ajandan iyidir; maç modu sırayla oynar ve kuralı doğru uygular; paralel deney = sıralı deney |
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

Yan menüde tahta boyutu (6×6 / 8×8 / 10×10), ajan (rastgele, üç hunt-target sürümü, olasılıksal,
oracle) ve tohumlar seçilir (11. hafta). Sekmeler:

| Sekme | Ne yapar | Hafta |
|---|---|---|
| **Canlı oyun** | Ajanı "1 atış / 10 atış / Sonuna kadar" ile adım adım oynatır; atışlar, isabetler ve batan gemiler renklerle görünür; "Gemileri göster" gizli gemileri açar; "Ajan modu" olasılıksal ajanın son kararda kullandığı yöntemi (tam sayım / Monte Carlo, yerleşim ya da örnek sayısı) gösterir; oyun bitince kayıt JSON olarak indirilir | 9, 11 |
| **Olasılık ısı haritası** (yan menü) | Her bilinmeyen hücrenin gemi olasılığı ve en olası hücre; küçük durumda tam sayım, 8×8/10×10'da 2.000 örnekli Monte Carlo — artık **her ajanla** ve her tahtada | 10 |
| **Ajana karşı oyna** | Siz ajanın gizli tahtasına düğmelerle ateş edersiniz, ajan sizin tahtanıza; önce bitiren kazanır. "Ajanın haritası" olasılıksal ajanın sizin tahtanız için hesapladığı olasılıkları gösterir | 10 |
| **İki ajan yarışı** | Recep'in maç modu: iki ajan ayrı tahtalarda sırayla oynar; tur tur izlenir | 10 (Recep) |
| **Kayıt izleme** | JSON kaydını kaydırıcıyla adım adım izler; istenirse o andaki olasılık haritası | 8, 11 |

Komut satırından maç: `python -m amiral_batti match --config 10x10 --a probabilistic --b hunt_target_plus --seed 3`
