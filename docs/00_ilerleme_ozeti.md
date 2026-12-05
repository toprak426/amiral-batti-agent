# İlerleme özeti ve sunum rehberi

*Grup 2 · Amiral Battı: Olasılıksal Gemi Bulma Ajanı*

Görev tablosundaki ilk üç haftalık işin (G, H, I sütunları) **tamamı bitti**. Aşağıdaki tablo
her görevi, onu karşılayan dosyalarla eşleştirir; sunumda her üye kendi satırını anlatabilir.

## 1. Görev → çıktı eşlemesi

| Üye | 1. görev | 2. görev | 3. görev |
|---|---|---|---|
| **Emir Mutlu** | ✅ CSP incelendi, Amiral Battı kısıtları (K1–K6) listelendi → `docs/03_csp_modeli.md` §1–2 | ✅ Yerleşimler CSP olarak modellendi, değişken/alan/kısıtlar örnekle yazıldı → `docs/03` §3, `amiral_batti/csp/model.py` | ✅ 6×6'da gözlemlerle tutarlı **bütün** yerleşimleri bulan geri izlemeli çözücü (MRV + ileri kontrol + simetri kırma) → `amiral_batti/csp/solver.py`, `tests/test_csp.py` |
| **Toprak Gürsoy** | ✅ Python ortamı (venv, `requirements.txt`, `pyproject.toml`); tahta, gemi yerleştirme, atış, ıskalama/isabet/battı kuralları → `amiral_batti/board.py`, `config.py` | ✅ Ortak ajan yapısı ve oyun döngüsü; kurallar testlerle doğrulandı → `agents/base.py`, `game.py`, `observation.py`, `tests/test_board.py`, `tests/test_game.py` | ✅ Oyun kaydı (JSON) ve tekrar oynatma; Streamlit demo iskeleti → `recording.py`, `cli.py`, `app/streamlit_app.py` |
| **Furkan Aydın** | ✅ DataGenetics olasılık yoğunluğu ve Monte Carlo incelendi; ajanın çalışma notu → `docs/04_olasilik_yontemi.md` §1 | ✅ Hücre olasılığının hesabı tasarlandı; küçük tahtalarda 7 örnek elle hesaplandı → `docs/04` §2–3 | ✅ Geçerli yerleşimlerden hücre olasılığı hesaplayan fonksiyon; elle hesaplanan örneklerle doğrulandı → `amiral_batti/probability.py`, `tests/test_probability.py` |
| **Recep Eray Genç** | ✅ Kurallara uygun, düzgün dağılımlı rastgele tahta üretimi (6×6, 8×8, 10×10 ve gemi setleri), sabit tohum → `amiral_batti/generator.py`, `tests/test_generator.py` | ✅ Rastgele ve hunt-target ajanları; her biri her tahtada 200'er oyunda test edildi → `agents/random_agent.py`, `agents/hunt_target.py`, `tests/test_agents.py` | ✅ Baseline'lar 3 tahtada 1.000'er oyunda çalıştırıldı; ortalama/medyan tabloya geçirildi → `experiments/run_baselines.py`, `results/baseline_summary.md` |
| **Bertuğ Has** | ✅ Stanford Go ve Trip Planner + DataGenetics özetlendi; PEAS ve ortam özellikleri yazıldı → `docs/01_ilgili_calismalar.md`, `docs/02_peas_ve_ortam.md` · ✅ GitHub deposu → github.com/toprak426/amiral-batti-agent | ✅ Aynı tahtalarda 1.000 oyun çalıştırıp atış ve süreyi kaydeden deney betiği; metrikler kesinleşti → `amiral_batti/experiment.py`, `docs/05_degerlendirme_metrikleri.md` | ✅ Raporun problem tanımı ve ilgili çalışmalar bölümleri; baseline grafikleri → `docs/06_rapor_taslagi.md`, `experiments/plot_baselines.py`, `results/figures/` |

Proje önerisindeki çalışma planına göre: **6. hafta ✅, 7. hafta ✅, 8. hafta ✅** (CSP modeli ve
6×6'da bütün yerleşimlerin hesaplanması), **9. hafta ✅** (olasılıksal ajan, aşağıdaki §1.1).
Sıradaki iş 10. hafta: Monte Carlo örnekleme ve oracle ajanı.

### 1.1 9. hafta: olasılıksal ajan

Öneri: *"Her hücre için gemi olasılığı hesaplayan olasılıksal ajan geliştirilecek, ajan en olası
hücreye atış yapacak."*

| İş | Durum | Dosyalar |
|---|---|---|
| `ProbabilisticAgent`: her turda CSP → bütün tutarlı yerleşimler → hücre olasılığı → en olası hücreye ateş; boş tahta haritası önbellekte | ✅ | `amiral_batti/agents/probabilistic.py` |
| Büyük tahtada geçici koruma: yerleşim sayısı çok büyükse o turda DataGenetics tarzı yaklaşık yöntem (10. haftada yerini Monte Carlo alacak) | ✅ | aynı dosya, `docs/04` §5 |
| Ajan kaydı; CLI ve Streamlit demosunda seçilebilir; demoda yöntem/yerleşim sayısı ve 8×8/10×10 haritası | ✅ | `agents/__init__.py`, `cli.py`, `app/streamlit_app.py` |
| Testler (her atış en olası hücre, isabet → komşu, öneri örneği, önbellek, tekrarlanabilirlik, büyük tahta, baseline'dan iyi) | ✅ | `tests/test_probabilistic.py` |
| 6×6'da 1.000 oyun, baseline'larla aynı tahtalarda; tablo, ikili karşılaştırmalar, grafik | ✅ | `experiments/run_probabilistic.py`, `experiments/plot_probabilistic.py`, `results/probabilistic_6x6_summary.md`, `results/figures/olasiliksal_6x6.png` |
| Belgeler: yöntem ve sonuç | ✅ | `docs/04` §5, `docs/06` §4, `docs/05`, `docs/07`, `README.md` |

## 2. Öne çıkan sonuçlar (sunum için)

1. **Ortam literatürle doğrulandı.** 10×10'da rastgele ajan medyan 97 atış (DataGenetics: 97);
   oyunların %16,4'ü 100 atışın tamamını gerektiriyor (DataGenetics: %17).
2. **Baseline'lar (10×10, 1.000 oyun, ortalama):** rastgele 95,3 → klasik hunt-target 66,2 →
   dama desenli 60,5 → dama + batan gemi bilgisi **53,7**. Olasılıksal ajanın geçmesi gereken çıta budur
   (DataGenetics'in olasılık yoğunluğu yöntemi: medyan 42).
3. **Tahta büyüdükçe akıllı ajanın kazancı artıyor:** en güçlü baseline rastgeleye göre 6×6'da %37,
   10×10'da %44 daha az atış yapıyor.
4. **CSP ölçeklenmesi:** boş tahtada tutarlı yerleşim sayısı 6×6'da **56.824** (0,01 sn),
   8×8'de **19.999.324** (~2,5 sn), 10×10'da **≈ 15 milyar** (Monte Carlo tahmini). Go projesindeki
   "büyük tahtada tam arama imkânsız" sonucunun bizdeki karşılığı.
5. **Öneri örneği çalışıyor:** D4 isabet, C4 ve D3 ıskalama → 4.266 yerleşim, E4 = D5 = 0,575;
   F4 de ıskalama olunca D5 = 0,70 > E4 = 0,45 (`results/figures/olasilik_haritalari_6x6.png`).
6. **Kalite:** 159 otomatik test; CSP çözücü kaba kuvvet sayımıyla birebir aynı sonucu veriyor.
7. **Olasılıksal ajan (9. hafta), 6×6, aynı 1.000 tahta:** ortalama **18,03** atış (medyan 18, en kötü
   27). En güçlü baseline 20,22'de kalıyor; fark 2,19 atış (%10,8). Aynı tahtada oyunların %63,6'sında
   daha iyi, %29,8'inde daha kötü. Bedeli karar süresi: atış başına ~9 ms
   (`results/probabilistic_6x6_summary.md`, `results/figures/olasiliksal_6x6.png`).
8. **Ön sonuç, 8×8 ve 10×10 (100'er oyun, oyunun başında geçici yaklaşık yöntemle):** olasılıksal ajan
   8×8'de 30,3 (en güçlü baseline 35,3; %14,1 daha az), 10×10'da 45,8 (51,98; %11,9 daha az) atış.
   Karar süresi atış başına ~170 ms (8×8) ve ~80 ms (10×10). Resmî sonuç Monte Carlo'dan sonra.

## 3. Sunum akışı önerisi (~10–12 dk)

| # | Slayt | Kim | Malzeme |
|---|---|---|---|
| 1 | Problem, araştırma sorusu, Go/Trip Planner ilhamı | Bertuğ | `docs/06` §1–2 |
| 2 | PEAS ve ortam özellikleri | Bertuğ | `docs/02` tablolar |
| 3 | Oyun ortamı ve mimari, ajan arayüzü | Toprak | `docs/07` §2–3 diyagram |
| 4 | Tahta üretimi (düzgün dağılım, tohum) ve baseline ajanlar | Recep | `generator.py` açıklaması, `docs/06` §3 ajan tablosu |
| 5 | Baseline sonuçları + DataGenetics ile doğrulama | Recep / Bertuğ | `baseline_ortalama_atis.png`, `baseline_tamamlanma_egrisi.png` |
| 6 | CSP modeli: değişkenler, alanlar, K1–K6 + örnek | Emir | `docs/03` §2–3 |
| 7 | Geri izlemeli çözücü ve yerleşim sayıları (6×6 → 10×10) | Emir | `docs/03` §4 tablolar |
| 8 | Olasılık tanımı, elle hesaplanan örnekler | Furkan | `docs/04` §2–3 |
| 9 | Olasılık haritaları (öneri örneği) | Furkan | `olasilik_haritalari_6x6.png` |
| 10 | **Canlı demo** | Toprak | aşağıdaki komutlar |
| 11 | Sonraki haftalar | herkes | §4 |

**Canlı demo komutları** (proje klasöründe, sanal ortam açıkken):

```bash
streamlit run app/streamlit_app.py
```

Arayüzde: 6×6 + Hunt-target seç → "10 atış" → soldan "CSP olasılık haritası"nı aç →
"Gemileri göster" ile gerçek yerleşimi göster. Ardından ajanı "Olasılıksal ajan" yapıp "Yeni oyun":
ajan her adımda haritadaki en olası hücreye ateş eder; "Ajan modu" satırı yerleşim sayısını gösterir. Yedek (internet/arayüz sorunu olursa) terminal demosu:

```bash
python -m amiral_batti csp --config 6x6 --hit D4 --miss C4 D3 F4
python -m amiral_batti play --config 10x10 --agent hunt_target_plus --board-seed 3 --steps
python -m amiral_batti play --config 6x6 --agent probabilistic --board-seed 3 --steps
python -m pytest
```

## 4. Sonraki haftalar (öneriye göre)

| Hafta | İş |
|---|---|
| 9 ✅ | `ProbabilisticAgent`: CSP + olasılık fonksiyonu, en olası hücreye ateş (6×6 tam sayım) |
| 10 | 8×8 / 10×10 için Monte Carlo örnekleme (düzgün örnekleme yöntemi seçimi); oracle ajanı |
| 11 | Bütün ajanlar 3 tahtada 1.000'er oyun; atış sayısı, süre, kazanma oranı, oracle'a uzaklık |
| 12 | Sonuç grafikleri, hata analizi; demoda iki ajanı yarıştırma (olasılıksal ajan demoda hazır) |
| 13–14 | Final raporu, sunum, canlı demo |

## 5. Dikkat edilecek notlar

- **DataGenetics sayıları:** makale **medyan** verir: rastgele 97, dama desenli hunt-target 64,
  olasılık yoğunluğu 42. Önerideki "66 / 65 / 44" değerleri makale metniyle örtüşmüyor; sunumda
  makaledeki değerleri kullanın (ayrıntı: `docs/01` §3).
- **Ek baseline:** göreve ek olarak hunt-target'ın iki varyantı (dama deseni; batan gemi bilgisi)
  eklendi. Olasılıksal ajan **en güçlü** baseline ile kıyaslanırsa sonuç daha inandırıcı olur.
- **Varsayımlar:** gemiler değebilir; gemi batınca hücreleri bildirilir; rakip rastgele yerleştirir
  (`docs/02`). Sunumda bir cümleyle belirtilmesi önerilir.

## 6. GitHub deposu

Proje https://github.com/toprak426/amiral-batti-agent adresinde. Klonlamak için:

```bash
git clone https://github.com/toprak426/amiral-batti-agent.git
```

`.gitignore` sanal ortamı (`.venv/`) ve önbellek dosyalarını dışarıda bırakır.
