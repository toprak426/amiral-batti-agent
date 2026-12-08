# Olasılıksal ajan bir oyunda, adım adım

Komut: `python experiments/plot_game_walkthrough.py` · Grafik: `results/figures/oyun_adim_adim.png`

Ana deney tahtalarından olasılıksal ajanın medyan atışla bitirdiği ilk tahta, aynı tohumlarla yeniden oynatıldı (oyun ana deneydekiyle aynı). *Durum*: aktif (batmamış gemiye ait) isabet yoksa arama, varsa hedef. *P(seçilen)*: ajanın ateş ettiği hücrenin o anki olasılığı; *2. en olası*: ateş edilmemiş hücreler arasında ikinci en yüksek olasılık.

## 6×6: tahta `2026:6x6:6`, 18 atış (medyan)

Gerçek yerleşim: 3'lik A2-C2, 2'lik A1-B1, 2'lik B4-C4

| # | Durum | Yöntem | Yerleşim / örnek | Seçilen hücre | P(seçilen) | 2. en olası | Sonuç |
|---:|---|---|---:|---|---:|---:|---|
| 1 | arama | tam sayım (CSP) | 56.824 yerleşim | C4 | 0,242 | 0,242 | isabet |
| 2 | hedef | tam sayım (CSP) | 13.768 yerleşim | C3 | 0,386 | 0,386 | ıskalama |
| 3 | hedef | tam sayım (CSP) | 8.448 yerleşim | B4 | 0,495 | 0,495 | battı (2'lik gemi) |
| 4 | arama | tam sayım (CSP) | 1.488 yerleşim | D5 | 0,215 | 0,214 | ıskalama |
| 5 | arama | tam sayım (CSP) | 1.168 yerleşim | D2 | 0,241 | 0,212 | ıskalama |
| 6 | arama | tam sayım (CSP) | 887 yerleşim | E4 | 0,241 | 0,241 | ıskalama |
| 7 | arama | tam sayım (CSP) | 673 yerleşim | F3 | 0,263 | 0,221 | ıskalama |
| 8 | arama | tam sayım (CSP) | 496 yerleşim | E1 | 0,260 | 0,258 | ıskalama |
| 9 | arama | tam sayım (CSP) | 367 yerleşim | A5 | 0,300 | 0,297 | ıskalama |
| 10 | arama | tam sayım (CSP) | 257 yerleşim | C6 | 0,362 | 0,354 | ıskalama |
| 11 | arama | tam sayım (CSP) | 164 yerleşim | A2 | 0,445 | 0,445 | isabet |
| 12 | hedef | tam sayım (CSP) | 73 yerleşim | A3 | 0,658 | 0,425 | ıskalama |
| 13 | hedef | tam sayım (CSP) | 25 yerleşim | B2 | 0,880 | 0,680 | isabet |
| 14 | hedef | tam sayım (CSP) | 18 yerleşim | C2 | 0,944 | 0,167 | battı (3'lik gemi) |
| 15 | arama | tam sayım (CSP) | 17 yerleşim | E6 | 0,176 | 0,176 | ıskalama |
| 16 | arama | tam sayım (CSP) | 14 yerleşim | F5 | 0,214 | 0,143 | ıskalama |
| 17 | arama | tam sayım (CSP) | 11 yerleşim | B1 | 0,182 | 0,182 | isabet |
| 18 | hedef | tam sayım (CSP) | 2 yerleşim | A1 | 0,500 | 0,500 | battı (2'lik gemi) |

## 10×10: tahta `2026:10x10:14`, 44 atış (medyan)

Gerçek yerleşim: 5'lik D4-H4, 4'lik H6-H9, 3'lik A6-A8, 3'lik C9-E9, 2'lik G6-G7

Kararların 20'i Monte Carlo (1.000 örnek; ilk atışta boş tahta haritası 50.000 örnek), 24'i tam sayımla verildi; ajan 21. atışta ilk kez tam sayıma geçti.

| # | Durum | Yöntem | Yerleşim / örnek | Seçilen hücre | P(seçilen) | 2. en olası | Sonuç |
|---:|---|---|---:|---|---:|---:|---|
| 1 | arama | Monte Carlo örnekleme | 50.000 örnek | F6 | 0,216 | 0,215 | ıskalama |
| 2 | arama | Monte Carlo örnekleme | 1.000 örnek | D5 | 0,251 | 0,247 | ıskalama |
| 3 | arama | Monte Carlo örnekleme | 1.000 örnek | G7 | 0,249 | 0,241 | isabet |
| 4 | hedef | Monte Carlo örnekleme | 1.000 örnek | G8 | 0,459 | 0,458 | ıskalama |
| 5 | hedef | Monte Carlo örnekleme | 1.000 örnek | F7 | 0,639 | 0,592 | ıskalama |
| 6 | hedef | Monte Carlo örnekleme | 1.000 örnek | G6 | 0,625 | 0,586 | battı (2'lik gemi) |
| 7 | arama | Monte Carlo örnekleme | 1.000 örnek | E4 | 0,266 | 0,242 | isabet |
| 8 | hedef | Monte Carlo örnekleme | 1.000 örnek | F4 | 0,443 | 0,425 | isabet |
| 9 | hedef | Monte Carlo örnekleme | 1.000 örnek | G4 | 0,663 | 0,605 | isabet |
| 10 | hedef | Monte Carlo örnekleme | 1.000 örnek | H4 | 0,642 | 0,628 | isabet |
| 11 | hedef | Monte Carlo örnekleme | 1.000 örnek | I4 | 0,577 | 0,547 | ıskalama |
| 12 | hedef | Monte Carlo örnekleme | 1.000 örnek | D4 | 1,000 | 0,253 | battı (5'lik gemi) |
| 13 | arama | Monte Carlo örnekleme | 1.000 örnek | B7 | 0,169 | 0,166 | ıskalama |
| 14 | arama | Monte Carlo örnekleme | 1.000 örnek | C3 | 0,184 | 0,174 | ıskalama |
| 15 | arama | Monte Carlo örnekleme | 1.000 örnek | H9 | 0,187 | 0,181 | isabet |
| 16 | hedef | Monte Carlo örnekleme | 1.000 örnek | G9 | 0,492 | 0,428 | ıskalama |
| 17 | hedef | Monte Carlo örnekleme | 1.000 örnek | H8 | 0,780 | 0,574 | isabet |
| 18 | hedef | Monte Carlo örnekleme | 1.000 örnek | H7 | 0,729 | 0,500 | isabet |
| 19 | hedef | Monte Carlo örnekleme | 1.000 örnek | H10 | 0,526 | 0,525 | ıskalama |
| 20 | hedef | Monte Carlo örnekleme | 1.000 örnek | H6 | 1,000 | 0,134 | battı (4'lik gemi) |
| 21 | arama | tam sayım (CSP) | 3.545 yerleşim | C6 | 0,133 | 0,131 | ıskalama |
| 22 | arama | tam sayım (CSP) | 3.073 yerleşim | D8 | 0,140 | 0,118 | ıskalama |
| 23 | arama | tam sayım (CSP) | 2.642 yerleşim | C9 | 0,129 | 0,107 | isabet |
| 24 | hedef | tam sayım (CSP) | 341 yerleşim | B9 | 0,411 | 0,411 | ıskalama |
| 25 | hedef | tam sayım (CSP) | 201 yerleşim | C8 | 0,672 | 0,363 | ıskalama |
| 26 | hedef | tam sayım (CSP) | 66 yerleşim | E9 | 1,000 | 1,000 | isabet |
| 27 | hedef | tam sayım (CSP) | 66 yerleşim | D9 | 1,000 | 0,061 | battı (3'lik gemi) |
| 28 | arama | tam sayım (CSP) | 66 yerleşim | B2 | 0,061 | 0,061 | ıskalama |
| 29 | arama | tam sayım (CSP) | 62 yerleşim | F1 | 0,065 | 0,065 | ıskalama |
| 30 | arama | tam sayım (CSP) | 58 yerleşim | G3 | 0,069 | 0,069 | ıskalama |
| 31 | arama | tam sayım (CSP) | 54 yerleşim | E2 | 0,074 | 0,074 | ıskalama |
| 32 | arama | tam sayım (CSP) | 50 yerleşim | J3 | 0,080 | 0,080 | ıskalama |
| 33 | arama | tam sayım (CSP) | 46 yerleşim | A5 | 0,087 | 0,087 | ıskalama |
| 34 | arama | tam sayım (CSP) | 42 yerleşim | H2 | 0,095 | 0,071 | ıskalama |
| 35 | arama | tam sayım (CSP) | 38 yerleşim | I7 | 0,079 | 0,079 | ıskalama |
| 36 | arama | tam sayım (CSP) | 35 yerleşim | C10 | 0,086 | 0,086 | ıskalama |
| 37 | arama | tam sayım (CSP) | 32 yerleşim | J6 | 0,094 | 0,094 | ıskalama |
| 38 | arama | tam sayım (CSP) | 29 yerleşim | I1 | 0,103 | 0,103 | ıskalama |
| 39 | arama | tam sayım (CSP) | 26 yerleşim | H5 | 0,115 | 0,115 | ıskalama |
| 40 | arama | tam sayım (CSP) | 23 yerleşim | D1 | 0,130 | 0,130 | ıskalama |
| 41 | arama | tam sayım (CSP) | 20 yerleşim | A8 | 0,150 | 0,150 | isabet |
| 42 | hedef | tam sayım (CSP) | 3 yerleşim | A9 | 0,667 | 0,667 | ıskalama |
| 43 | hedef | tam sayım (CSP) | 1 yerleşim | A7 | 1,000 | 1,000 | isabet |
| 44 | hedef | tam sayım (CSP) | 1 yerleşim | A6 | 1,000 | 0,000 | battı (3'lik gemi) |
