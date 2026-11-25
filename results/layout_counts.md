# Boş tahtada geçerli filo yerleşimi sayısı

| Tahta | Gemiler | Konum sayıları çarpımı | Tam sayım (CSP) | Süre | Monte Carlo tahmini (±%95) | Çakışmama oranı |
|---|---|---:|---:|---:|---:|---:|
| 6x6 | 3, 2, 2 | 172.800 | 56.824 | 0.01 sn | 56.841 ± 127 | 0.6579 |
| 8x8 | 4, 3, 3, 2 | 82.575.360 | 19.999.324 | 2.44 sn | 20.036.085 ± 63.948 | 0.4853 |
| 10x10 | 5, 4, 3, 3, 2 | 77.414.400.000 | pratikte imkânsız | - | 14.989.750.272 ± 58.432.877 | 0.3873 |

Notlar:
- Özdeş gemilerin yer değiştirmesi aynı yerleşim sayılır (simetri kırma); örn. 6x6'daki iki 2'lik gemi.
- Monte Carlo tahmini 400.000 rastgele denemeyle yapılmıştır; 6x6 ve 8x8'de tam sayımla uyumu tahmini doğrular.
- 8x8 tam sayımında ölçülen hızla (saniyede ~8.2 milyon yerleşim) 10x10'daki ~15 milyar yerleşimi yalnızca saymak bile ~31 dakika sürerdi. Olasılıksal ajan bunu oyun boyunca her atışta (10x10'da onlarca kez) ve 1.000 oyun için yapmak zorunda olduğundan 10x10'da tam sayım yerine Monte Carlo örnekleme kullanılacaktır.

## Çözücü yöntemlerinin karşılaştırması (6x6, D4 isabet, C4 ve D3 ıskalama)

| Yöntem | Bulunan çözüm | Denenen düğüm | Budanan dal | Süre (ms) |
|---|---:|---:|---:|---:|
| Düz geri izleme | 8.532 | 85.108 | 20.472 | 112.8 |
| + simetri kırma | 4.266 | 85.108 | 51.972 | 87.6 |
| + ileri kontrol (forward checking) | 4.266 | 30.055 | 24.517 | 60.5 |
| + MRV (tam yöntem) | 4.266 | 30.055 | 24.517 | 58.7 |

Simetri kırma kapalıyken her yerleşim iki kez (iki özdeş 2'lik geminin iki sıralaması) bulunur.
