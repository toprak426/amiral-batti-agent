# Tam sayım ve Monte Carlo örnekleme karşılaştırması (6x6)

Sorumlu: Emir Mutlu (10.–11. hafta). Komut: `python experiments/compare_exact_vs_sampling.py`

## 1. Düzgünlük testi

3x3 tahta, gemiler (3, 2): 36 tutarlı yerleşim, 36.000 örnek (beklenen her biri 1.000). Gözlenen en az 948, en çok 1.052; ki-kare = 29.1 (35 sd, %5 kritik değer 49.8). **Düzgün dağılım reddedilmiyor.**

## 2. 6x6'da doğruluk

Olasılıksal ajanın 40 gerçek oyunundan 229 konum (0., 3., 6., 9., 12. ve 15. atışlardan sonra); bunların 77'inde aktif isabet var. Hata yalnızca ateş edilmemiş hücrelerde ölçüldü. Tam sayım konum başına ortalama 31 ms sürdü.

| N | Ortalama en büyük hata | Ortalama mutlak hata | Teorik std. hata (p=0,5) | Aynı karar | Olasılık kaybı | ms/konum |
|---:|---:|---:|---:|---:|---:|---:|
| 30 | 0.147 | 0.0479 | 0.091 | %52.8 | 0.0190 | 0.1 |
| 100 | 0.080 | 0.0263 | 0.050 | %65.9 | 0.0076 | 0.3 |
| 300 | 0.046 | 0.0149 | 0.029 | %71.6 | 0.0041 | 0.6 |
| 1.000 | 0.025 | 0.0082 | 0.016 | %79.9 | 0.0022 | 1.9 |
| 3.000 | 0.014 | 0.0048 | 0.009 | %85.2 | 0.0011 | 5.6 |
| 10.000 | 0.008 | 0.0027 | 0.005 | %90.0 | 0.0004 | 18.8 |

- **Aynı karar:** Monte Carlo'nun seçtiği hücre, tam sayımın en olası hücrelerinden biri mi (eşitlikler dahil)? Seçim farklı olduğunda bunun nedeni, olasılıkları birbirine çok yakın hücrelerin sırasının örnekleme gürültüsüyle yer değiştirmesidir.
- **Olasılık kaybı:** seçilen hücrenin gerçek (tam sayım) olasılığının, en iyi hücrenin olasılığından ortalama ne kadar düşük olduğu. Karar farklı olsa bile seçilen hücre en iyiye çok yakındır; bu yüzden atış sayısı örnek sayısından neredeyse etkilenmez (`results/sample_size_summary.md`).
- Hata N ile yaklaşık 1/√N hızında düşer (örnek sayısı 100 kat → hata 10 kat).
