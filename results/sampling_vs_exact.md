# Tam sayım ve Monte Carlo örnekleme karşılaştırması (6x6)

Sorumlu: Emir Mutlu (10.–11. hafta). Komut: `python experiments/compare_exact_vs_sampling.py`

## 1. Düzgünlük testi

3x3 tahta, gemiler (3, 2): 36 tutarlı yerleşim, 36.000 örnek (beklenen her biri 1.000). Gözlenen en az 948, en çok 1.052; ki-kare = 29.1 (35 sd, %5 kritik değer 49.8). **Düzgün dağılım reddedilmiyor.**

## 2. 6x6'da doğruluk

Olasılıksal ajanın 40 gerçek oyunundan 229 konum (0., 3., 6., 9., 12. ve 15. atışlardan sonra); bunların 77'inde aktif isabet var. Hata yalnızca ateş edilmemiş hücrelerde ölçüldü. Tam sayım konum başına ortalama 31 ms sürdü.

| N | Ortalama en büyük hata | Ortalama mutlak hata | Teorik std. hata (p=0,5) | Aynı karar | Olasılık kaybı | ms/konum |
|---:|---:|---:|---:|---:|---:|---:|
| 30 | 0.146 | 0.0476 | 0.091 | %52.4 | 0.0167 | 0.2 |
| 100 | 0.080 | 0.0261 | 0.050 | %65.9 | 0.0082 | 0.3 |
| 300 | 0.046 | 0.0148 | 0.029 | %71.2 | 0.0043 | 0.8 |
| 1.000 | 0.025 | 0.0082 | 0.016 | %80.3 | 0.0021 | 2.6 |
| 3.000 | 0.015 | 0.0048 | 0.009 | %85.2 | 0.0010 | 7.7 |
| 10.000 | 0.008 | 0.0026 | 0.005 | %90.8 | 0.0003 | 25.7 |

- **Aynı karar:** Monte Carlo'nun seçtiği hücre, tam sayımın en olası hücrelerinden biri mi (eşitlikler dahil)? Seçim farklı olduğunda bunun nedeni, olasılıkları birbirine çok yakın hücrelerin sırasının örnekleme gürültüsüyle yer değiştirmesidir.
- **Olasılık kaybı:** seçilen hücrenin gerçek (tam sayım) olasılığının, en iyi hücrenin olasılığından ortalama ne kadar düşük olduğu. Karar farklı olsa bile seçilen hücre en iyiye çok yakındır; bu yüzden atış sayısı örnek sayısından neredeyse etkilenmez (`results/sample_size_summary.md`).
- Hata N ile yaklaşık 1/√N hızında düşer (örnek sayısı 100 kat → hata 10 kat).
