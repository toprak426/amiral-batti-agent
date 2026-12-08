# İlerleme özeti ve sunum rehberi

*Grup 2 · Amiral Battı: Olasılıksal Gemi Bulma Ajanı*

Görev tablosundaki **6.–12. haftaların işi tamamlandı** (okul haftaları; 13.–14. haftalar sunum). Aşağıdaki
tablolar her görevi, onu karşılayan dosyalarla eşleştirir; sunumda her üye kendi satırını
anlatabilir.

## 1. Görev → çıktı eşlemesi

### 1.1 6.–8. hafta

| Üye | 6. hafta | 7. hafta | 8. hafta |
|---|---|---|---|
| **Emir Mutlu** | ✅ CSP incelendi, Amiral Battı kısıtları (K1–K6) listelendi → `docs/03_csp_modeli.md` §1–2 | ✅ Yerleşimler CSP olarak modellendi, değişken/alan/kısıtlar örnekle yazıldı → `docs/03` §3, `amiral_batti/csp/model.py` | ✅ 6×6'da gözlemlerle tutarlı **bütün** yerleşimleri bulan geri izlemeli çözücü (MRV + ileri kontrol + simetri kırma) → `amiral_batti/csp/solver.py`, `tests/test_csp.py` |
| **Toprak Gürsoy** | ✅ Python ortamı (venv, `requirements.txt`, `pyproject.toml`); tahta, gemi yerleştirme, atış, ıskalama/isabet/battı kuralları → `amiral_batti/board.py`, `config.py` | ✅ Ortak ajan yapısı ve oyun döngüsü; kurallar testlerle doğrulandı → `agents/base.py`, `game.py`, `observation.py`, `tests/test_board.py`, `tests/test_game.py` | ✅ Oyun kaydı (JSON) ve tekrar oynatma; Streamlit demo iskeleti → `recording.py`, `cli.py`, `app/streamlit_app.py` |
| **Furkan Aydın** | ✅ DataGenetics olasılık yoğunluğu ve Monte Carlo incelendi; ajanın çalışma notu → `docs/04_olasilik_yontemi.md` §1 | ✅ Hücre olasılığının hesabı tasarlandı; küçük tahtalarda 7 örnek elle hesaplandı → `docs/04` §2–3 | ✅ Geçerli yerleşimlerden hücre olasılığı hesaplayan fonksiyon; elle hesaplanan örneklerle doğrulandı → `amiral_batti/probability.py`, `tests/test_probability.py` |
| **Recep Eray Genç** | ✅ Kurallara uygun, düzgün dağılımlı rastgele tahta üretimi (6×6, 8×8, 10×10 ve gemi setleri), sabit tohum → `amiral_batti/generator.py`, `tests/test_generator.py` | ✅ Rastgele ve hunt-target ajanları; her biri her tahtada 200'er oyunda test edildi → `agents/random_agent.py`, `agents/hunt_target.py`, `tests/test_agents.py` | ✅ Baseline'lar 3 tahtada 1.000'er oyunda çalıştırıldı; ortalama/medyan tabloya geçirildi → `experiments/run_baselines.py`, `results/baseline_summary.md` |
| **Bertuğ Has** | ✅ Stanford Go ve Trip Planner + DataGenetics özetlendi; PEAS ve ortam özellikleri yazıldı → `docs/01_ilgili_calismalar.md`, `docs/02_peas_ve_ortam.md` · ✅ GitHub deposu → github.com/toprak426/amiral-batti-agent | ✅ Aynı tahtalarda 1.000 oyun çalıştırıp atış ve süreyi kaydeden deney betiği; metrikler kesinleşti → `amiral_batti/experiment.py`, `docs/05_degerlendirme_metrikleri.md` | ✅ Raporun problem tanımı ve ilgili çalışmalar bölümleri; baseline grafikleri → `docs/06_rapor_taslagi.md`, `experiments/plot_baselines.py`, `results/figures/` |

### 1.2 9.–11. hafta

| Üye | 9. hafta | 10. hafta | 11. hafta |
|---|---|---|---|
| **Emir Mutlu** | ✅ Çözücü kısıt yayılımı (ileri kontrol, isabet kapsama budaması) ve budamayla hızlandırıldı; 6×6 ve 8×8 çözüm süreleri ölçüldü → `docs/03` §5, `results/solver_timing.md` | ✅ Gözlemlerle tutarlı **düzgün dağılımlı** rastgele yerleşim örnekleyicisi (Furkan ile); doğruluğu 6×6'da tam sonuçla karşılaştırıldı → `amiral_batti/sampling.py`, `tests/test_sampling.py`, `docs/03` §6 | ✅ Tam sayım ile örnekleme farkları incelendi; çözücünün tahta boyutuna göre süre grafiği → `experiments/compare_exact_vs_sampling.py`, `experiments/solver_timing.py`, `results/figures/ornekleme_vs_tam.png`, `results/figures/cozucu_sure.png`, `docs/03` §7 |
| **Toprak Gürsoy** | ✅ Demoda tahta, atışlar ve batan gemiler görselleştirildi; bütün ajanlar (olasılıksal ve oracle dahil) arayüze bağlandı → `app/streamlit_app.py` | ✅ Her hücrenin gemi olasılığını gösteren ısı haritası (her tahtada, her ajanla); **kullanıcının ajana karşı oynadığı mod** → "Ajana karşı oyna" sekmesi, `docs/07` §6 | ✅ Hamleler adım adım izlenebiliyor (canlı oyun, iki ajan yarışı, kayıt izleme + o andaki olasılık haritası); ajan ve tahta boyutu seçenekleri → `docs/07` §6 |
| **Furkan Aydın** | ✅ Olasılıksal ajan: her atıştan sonra olasılıkları günceller, en olası hücreye ateş eder; 6×6'da ilk deney → `amiral_batti/agents/probabilistic.py`, `results/probabilistic_6x6_summary.md` | ✅ 8×8 ve 10×10 için Monte Carlo örnekleme ajana eklendi (Emir ile); büyük tahtalarda ilk sonuçlar → `docs/04` §5, `results/sample_size_summary.md` | ✅ Örnek sayısının atış sayısına ve karar süresine etkisi ölçüldü; N = 1.000 seçildi → `experiments/sample_size_study.py`, `results/figures/ornek_sayisi.png`, `docs/04` §6 |
| **Recep Eray Genç** | ✅ Hunt-target'a dama deseni (parite) varyantı eklendi ve normal hâliyle karşılaştırıldı → `amiral_batti/agents/hunt_target.py`, `results/baseline_summary.md` | ✅ İki ajanın ayrı tahtalarda aynı anda (sırayla) oynadığı **ikili karşılaştırma (maç) modu**; rövanşlı kazanma oranı → `amiral_batti/match.py`, `python -m amiral_batti match`, demoda "İki ajan yarışı" | ✅ Bütün ajanlar üç tahtada 1.000'er oyunluk **ana deneyde**; atış, karar süresi ve kazanma oranları kaydedildi → `experiments/run_main_experiment.py`, `results/main_games.csv`, `results/main_summary.md` |
| **Bertuğ Has** | ✅ **Üst sınır (oracle) ajanı**: ilk isabette geminin tamamı açıklanır; baseline'larla karşılaştırıldı → `amiral_batti/agents/oracle.py`, `results/main_summary.md` | ✅ Ara sonuçlar toplanıp ilerleme özeti hazırlandı (bu belge); ajanların en çok zorlandığı tahtalar incelendi → `experiments/analyze_hard_boards.py`, `results/hard_boards.md` | ✅ Ana deney tabloları ve grafikleri: atış sayısı dağılımı, karar süresi, kazanma oranı → `experiments/plot_main_results.py`, `results/figures/ana_*.png`, `docs/08_ana_deney_sonuclari.md` |

### 1.3 Ana deneyden sonra yapılan düzeltmeler (12. hafta öncesi)

12. haftanın rapor işlerine geçmeden önce ana deneyde görülen zayıf noktalar ele alındı
(sorumlu: Emir Mutlu; ayrıntı `docs/04` §7):

- ✅ **Monte Carlo örnekleyicisi yenilendi:** ilk sürümde aktif isabet sayısı arttıkça kabul oranı
  çöküyor, bazı turlarda istenen örnek sayısına ulaşılamıyordu. Yeni "isabet kapsamalı" yöntem yine
  tam düzgün; kabul oranı isabet sayısıyla düşmüyor, 10×10'da karar süresi atış başına 20,3'ten
  17,1 ms'ye indi → `amiral_batti/sampling.py`, `docs/03` §6, `results/sampler_comparison.md`.
  Etkilenen bütün deneyler yeniden çalıştırıldı (6×6 sonuçları değişmedi; orada her tur tam sayım).
- ✅ **DataGenetics ile aynı ortamda karşılaştırma:** makalenin olasılık yoğunluğu yöntemi ajan olarak
  eklendi (`datagenetics`) ve olasılıksal ajanla aynı 3.000'er tahtada oynatıldı. Atış sayısı neredeyse
  aynı (yalnızca 8×8'de ajanımız 0,3 atış iyi); makaledeki medyan 42 bizim ortamımızda bu yöntemle de
  çıkmıyor (44) → `experiments/datagenetics_comparison.py`, `results/datagenetics_comparison.md`.
- ✅ **Açgözlü kurala iki iyileştirme denendi** (küçük gemi ağırlıklı arama, iki adım ileri bakış);
  ikisi de anlamlı kazanç vermedi, benimsenmedi. Ağırlıklandırma en iyi hâlinde −0,43 ± 0,51 atış;
  her turda ileri bakış ajanı 3,1 atış kötüleştirdi → `experiments/search_rule_trials.py`,
  `results/search_rule_trials.md`.
- ✅ **Küçük hatalar:** demoda ve komut satırında binlik ayırıcı, hücre listesindeki virgülleri de
  noktaya çeviriyordu ("E4, D5" → "E4. D5"); boş tahtanın ısı haritası ajanın kullandığı haritadan
  farklı (daha az örnekli) hesaplanıyordu; tahta üretimi açıklamasındaki bir yanlış düzeltildi.

### 1.4 12. hafta

Final raporu tek belgede toplandı: [`docs/09_final_rapor.md`](09_final_rapor.md), PDF'i
`Amiral_Batti_Ajani_Final_Rapor.pdf` (`python tools/build_report.py`). Bölümler görev dağılımına göre
yazıldı; her üyenin kendi bölümünü sunumdan önce okuyup gerekirse düzeltmesi önerilir.

| Üye | 12. hafta görevi | Çıktı |
|---|---|---|
| **Emir Mutlu** | ✅ Raporun yöntem bölümü: CSP modeli ve olasılık hesabı somut bir örnekle | `docs/09` §4 (CSP, çözücü, hücre olasılığı, elle hesaplanan örnek, Monte Carlo) |
| **Toprak Gürsoy** | ✅ Demo: video yerine sunumda **canlı demo** (grup kararı); demo arayüzü yeniden tasarlandı | `app/` (6 sayfa, SVG tahta, sonuç panosu), `docs/07` §6, `docs/09` §12.2, `tests/test_app.py` |
| **Furkan Aydın** | ✅ Olasılıksal ajanın bir oyundaki kararları adım adım | `experiments/plot_game_walkthrough.py`, `results/game_walkthrough.md`, `results/figures/oyun_adim_adim.png`, `docs/09` §5 |
| **Recep Eray Genç** | ✅ Deney sonuçları: ana yöntemin baseline ve oracle ile karşılaştırmalı yorumu | `docs/09` §6–7 |
| **Bertuğ Has** | ✅ Hata analizi ve etik değerlendirme; README; bölümlerin birleştirilmesi | `docs/09` §8–9, `README.md`, `tools/build_report.py` |

Ayrıca öneride "zaman kalırsa" diye geçen **zor rakip** ek deneyi yapıldı: gemiler ajanın boş tahtada
en düşük olasılık verdiği hücrelere yerleştirilince olasılıksal ajan ~4,5 atış kötüleşiyor
(`experiments/adversarial_experiment.py`, `results/adversarial_summary.md`, `docs/08` §6, `docs/09` §8.4).

Proje önerisindeki çalışma planına göre: **6.–12. haftalar ✅** (oyun ortamı ve tahta üretimi,
baseline'lar, CSP ve tam sayım, olasılıksal ajan, Monte Carlo ve oracle, bütün ajanların 3 tahtada
1.000'er oyunluk karşılaştırması, final raporu, demo). Sıradaki iş 13.–14. hafta sunumu (§3–4).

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
6. **Kalite:** 209 otomatik test; CSP çözücü kaba kuvvet sayımıyla, Monte Carlo örnekleyici tam
   sayımla tutarlı (düzgünlük testi geçiyor, N = 1.000'de en büyük hata ~0,025).
7. **Ana deney (6 ajan × 3 tahta × 1.000 oyun, aynı tahtalar):** olasılıksal ajan bütün tahtalarda
   en güçlü baseline'ı geçiyor ve fark tahta büyüdükçe artıyor:

   | | 6×6 | 8×8 | 10×10 |
   |---|---:|---:|---:|
   | En güçlü baseline | 20,22 | 35,48 | 53,73 |
   | **Olasılıksal ajan** | **18,03** (−%10,8) | **29,06** (−%18,1) | **45,01** (−%16,2) |
   | Oracle (üst sınır) | 16,54 | 27,36 | 42,48 |
   | Kapatılan fark (baseline → oracle) | %60 | %79 | %78 |
   | Maç kazanma oranı (olasılıksal vs en güçlü baseline) | 0,65 | 0,78 | 0,75 |

   Ayrıntı ve grafikler: `docs/08_ana_deney_sonuclari.md`.
8. **Monte Carlo:** 10×10'da 1.000 örnekli harita ~4–6 ms; örnek sayısı (25–2.000) atış sayısını
   neredeyse etkilemiyor, N = 1.000 doğruluk için seçildi (`docs/04` §6). 10×10'da kararların %45'i
   Monte Carlo, %55'i tam sayımla veriliyor; son çare yöntemine hiç düşülmüyor.
9. **Zor tahtalar:** zorluk tahtadan çok arama yolundan geliyor; kenara yerleşmiş gemiler ajanı
   zorluyor, en uzun oyunlarda zaman hep son kalan 2'lik gemiyi ararken kaybediliyor (`docs/08` §5).
10. **Dikkat (DataGenetics):** makale olasılık yoğunluğu yöntemi için medyan 42 bildiriyor; bizim ajanımız
    medyan 44 (oracle 42). Makalenin yöntemi aynı ortamda oynatıldığında o da medyan 44 veriyor ve
    ortalamada ajanımızla aynı (yalnızca 8×8'de ajanımız 0,3 atış iyi). Yani fark yöntemden değil
    ortamdan geliyor. Sunumda şunu da dürüstçe söyleyin: atış sayısında tam olasılık hesabımız, gemileri
    ayrı sayan çok daha ucuz yöntemden belirgin biçimde iyi değil; farkı olasılıkların doğruluğunda
    (`docs/04` §7).
11. **Zor rakip (sınırlılık):** gemiler ajanın en geç bakacağı kenar hücrelerine konunca olasılıksal
    ajan ~4,5 atış kötüleşiyor, en güçlü baseline etkilenmiyor. Ajanın üstünlüğü 10×10'da 8,7'den 3,8
    atışa iniyor, 6×6'da tersine dönüyor: ajanın gücü "rakip rastgele yerleştirir" varsayımına bağlı
    (`docs/09` §8.4, `results/figures/zor_rakip.png`).

## 3. Sunum akışı önerisi (~15 dk)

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
| 10 | Monte Carlo örnekleyici ve tam sayımla karşılaştırma | Emir | `docs/03` §6–7, `cozucu_sure.png`, `ornekleme_vs_tam.png` |
| 11 | Olasılıksal ajan + Monte Carlo, örnek sayısı deneyi | Furkan | `docs/04` §5–6, `ornek_sayisi.png` |
| 12 | Oracle ve ana deney sonuçları | Bertuğ / Recep | `docs/08` §2, `ana_ortalama_atis.png`, `ana_tamamlanma.png` |
| 13 | Maç modu ve kazanma oranları | Recep | `docs/08` §3, `ana_kazanma_orani.png` |
| 14 | Zor tahtalar ve zor rakip deneyi | Bertuğ | `docs/09` §8, `zor_tahtalar.png`, `zor_rakip.png` |
| 15 | **Canlı demo**: canlı oyun, ajana karşı oyna, iki ajan yarışı | Toprak | aşağıdaki adımlar |
| 16 | Etik, sınırlılıklar, sonuç | herkes | `docs/09` §9–10 |

**Canlı demo komutları** (proje klasöründe, sanal ortam açıkken):

```bash
streamlit run app/streamlit_app.py
```

Arayüzde:

Ayarlar (tahta, ajan, gemi yerleşimi, gemileri göster, ısı haritası) soldaki menüdedir ve bütün
sayfalar için geçerlidir; sayfalar üstteki gezinme çubuğundan açılır.

1. **Canlı oyun:** soldan 10×10 + "Olasılıksal ajan" seç, "Olasılık ısı haritası"nı aç → "10 atış"
   (ya da hız "Normal"de **Oynat**). Hücrelerdeki sayılar olasılıklardır; kesikli yeşil çerçeve en olası
   hücre. Sağdaki "Ajanın son kararı" kartı hücreyi, yöntemi (Monte Carlo / tam sayım), olasılığı ve
   kaç yerleşime dayandığını gösterir. "Gizli gemileri göster" ile gerçek yerleşim açılır.
2. **Ajana karşı:** 6×6'da hocaya ya da bir arkadaşa ajanın tahtasına tıklayarak birkaç atış yaptır;
   "Ajanın düşüncesini göster" ajanın sizin tahtanızda nereyi düşündüğünü gösterir.
3. **Ajan yarışı:** olasılıksal ajan ile en güçlü baseline'ı "Sonuna kadar" yarıştır.
4. **Sonuçlar:** ana deneyin özeti (kartlar, grafik, tablo) tahta seçilerek gösterilir; slayt yerine
   buradan anlatılabilir.
5. İsteğe bağlı: soldan "Zor rakip" yerleşimini seçip aynı oyunu tekrarla (ajan kenar gemilerinde
   zorlanır, §2 madde 11).

Yedek (arayüz sorunu olursa) terminal demosu:

```bash
python -m amiral_batti csp --config 6x6 --hit D4 --miss C4 D3 F4
python -m amiral_batti match --config 10x10 --a probabilistic --b hunt_target_plus --seed 3
python -m amiral_batti play --config 10x10 --agent oracle --board-seed 3 --steps
python -m pytest
```

## 4. Sıradaki iş: 13.–14. hafta sunum

- Her üye final raporundaki kendi bölümünü okuyup gerekirse düzeltir (§1.4); düzeltmeden sonra PDF
  `python tools/build_report.py` ile yeniden üretilir.
- Slaytlar §3'teki akışa göre hazırlanır; grafikler `results/figures/` klasöründe, sayılar
  `docs/09` ve demo arayüzünün **Sonuçlar** sayfasında.
- Canlı demo sunumu yapacak bilgisayarda bir kez denenir (`pip install -r requirements.txt`,
  Streamlit ≥ 1.56); internet bağlantısı gerekmez.

## 5. Dikkat edilecek notlar

- **DataGenetics sayıları:** makale **medyan** verir: rastgele 97, dama desenli hunt-target 64,
  olasılık yoğunluğu 42. Önerideki "66 / 65 / 44" değerleri makale metniyle örtüşmüyor; sunumda
  makaledeki değerleri kullanın (ayrıntı: `docs/01` §3).
- **Ek baseline:** göreve ek olarak hunt-target'ın iki varyantı (dama deseni; batan gemi bilgisi)
  eklendi. Olasılıksal ajan **en güçlü** baseline ile kıyaslanırsa sonuç daha inandırıcı olur.
- **Varsayımlar:** gemiler değebilir; gemi batınca hücreleri bildirilir; rakip rastgele yerleştirir
  (`docs/02`). Sunumda bir cümleyle belirtilmesi önerilir; son varsayımın bozulunca ne olduğunu zor
  rakip deneyi gösteriyor (§2 madde 11).

## 6. GitHub deposu

Proje https://github.com/toprak426/amiral-batti-agent adresinde. Klonlamak için:

```bash
git clone https://github.com/toprak426/amiral-batti-agent.git
```

`.gitignore` sanal ortamı (`.venv/`) ve önbellek dosyalarını dışarıda bırakır.
