# Ajanların en çok zorlandığı tahtalar

Sorumlu: Bertuğ Has (10. hafta). Veri: ana deney (`results/main_games.csv`), olasılıksal ajan. Komut: `python experiments/analyze_hard_boards.py`

## 6x6

**1. Zor tahta herkes için zor mu?** Olasılıksal ajanın atış sayısının aynı tahtalarda diğer ajanlarla korelasyonu:

- hunt_target_plus: r = 0.03
- oracle: r = 0.33
- random: r = 0.02

**2. Zor tahtaları ne ayırıyor?**

| Özellik | En kolay %5 | Bütün tahtalar | En zor %5 | Atış ile korelasyon |
|---|---:|---:|---:|---:|
| Bitişik gemi çifti | 1.26 | 0.72 | 0.64 | -0.18 |
| Kenardaki gemi hücresi | 1.36 | 3.34 | 4.24 | 0.39 |
| Bütünüyle kenardaki gemi | 0.18 | 1.07 | 1.48 | 0.39 |
| **Atış (olasılıksal ajan)** | 10.1 | 18.0 | 24.7 | – |

**3. Zaman nerede kaybediliyor?** Son bulunan geminin uzunluğu ve son gemiye ilk isabetin kaçıncı atışta geldiği (olasılıksal ajan, yeniden oynatma):

| Grup | Son gemi 2'lik | Son gemi 3'lik | Son gemi bulunduğu atış | Son gemiyi bitirmek |
|---|---:|---:|---:|---:|
| En zor %5 (50 tahta) | %100 | %0 | 23.5 | 1.2 atış |
| Rastgele 200 tahta | %81 | %19 | 16.4 | 2.0 atış |

En zor tahta (`2026:6x6:33`, 27 atış, 20 ıskalama; son bulunan gemi 2'lik, 26. atışta):

```
     A B C D E F
  1  o . o o . #
  2  o o . o o #
  3  . o o o . #
  4  o . o o # #
  5  . o o . o o
  6  o # # o o .
```

## 8x8

**1. Zor tahta herkes için zor mu?** Olasılıksal ajanın atış sayısının aynı tahtalarda diğer ajanlarla korelasyonu:

- hunt_target_plus: r = -0.01
- oracle: r = 0.30
- random: r = -0.02

**2. Zor tahtaları ne ayırıyor?**

| Özellik | En kolay %5 | Bütün tahtalar | En zor %5 | Atış ile korelasyon |
|---|---:|---:|---:|---:|
| Bitişik gemi çifti | 1.58 | 1.09 | 1.28 | -0.03 |
| Kenardaki gemi hücresi | 2.28 | 4.34 | 5.88 | 0.21 |
| Bütünüyle kenardaki gemi | 0.40 | 1.11 | 1.68 | 0.23 |
| **Atış (olasılıksal ajan)** | 18.4 | 29.1 | 42.5 | – |

**3. Zaman nerede kaybediliyor?** Son bulunan geminin uzunluğu ve son gemiye ilk isabetin kaçıncı atışta geldiği (olasılıksal ajan, yeniden oynatma):

| Grup | Son gemi 2'lik | Son gemi 3'lik | Son gemi 4'lik | Son gemi bulunduğu atış | Son gemiyi bitirmek |
|---|---:|---:|---:|---:|---:|
| En zor %5 (50 tahta) | %100 | %0 | %0 | 41.2 | 1.2 atış |
| Rastgele 200 tahta | %52 | %42 | %6 | 26.4 | 2.3 atış |

En zor tahta (`2026:8x8:360`, 49 atış, 37 ıskalama; son bulunan gemi 2'lik, 48. atışta):

```
     A B C D E F G H
  1  o . o . o # . o
  2  o o o o . # o .
  3  . o . o o # o o
  4  o o o # # o . o
  5  o o . o o . o .
  6  . o o o o o . o
  7  o o o . o # # #
  8  o . o o # # # #
```

## 10x10

**1. Zor tahta herkes için zor mu?** Olasılıksal ajanın atış sayısının aynı tahtalarda diğer ajanlarla korelasyonu:

- hunt_target_plus: r = -0.00
- oracle: r = 0.18
- random: r = 0.04

**2. Zor tahtaları ne ayırıyor?**

| Özellik | En kolay %5 | Bütün tahtalar | En zor %5 | Atış ile korelasyon |
|---|---:|---:|---:|---:|
| Bitişik gemi çifti | 1.78 | 1.37 | 1.46 | 0.00 |
| Kenardaki gemi hücresi | 3.34 | 5.04 | 6.10 | 0.13 |
| Bütünüyle kenardaki gemi | 0.68 | 1.16 | 1.54 | 0.17 |
| **Atış (olasılıksal ajan)** | 28.9 | 45.0 | 64.6 | – |

**3. Zaman nerede kaybediliyor?** Son bulunan geminin uzunluğu ve son gemiye ilk isabetin kaçıncı atışta geldiği (olasılıksal ajan, yeniden oynatma):

| Grup | Son gemi 2'lik | Son gemi 3'lik | Son gemi 4'lik | Son gemi 5'lik | Son gemi bulunduğu atış | Son gemiyi bitirmek |
|---|---:|---:|---:|---:|---:|---:|
| En zor %5 (50 tahta) | %100 | %0 | %0 | %0 | 63.4 | 1.2 atış |
| Rastgele 200 tahta | %52 | %36 | %8 | %4 | 43.1 | 2.3 atış |

En zor tahta (`2026:10x10:900`, 70 atış, 53 ıskalama; son bulunan gemi 2'lik, 69. atışta):

```
     A B C D E F G H I J
  1  o . o . o . o . o .
  2  . o . o . o o o . o
  3  o # # # o o . o # o
  4  o # o # # # o . # .
  5  . # . o # # o o # o
  6  o # o . o o . . # o
  7  . # o . o . o o o .
  8  o # o o . o o . o o
  9  o o . o o . o o . o
 10  . o o o . o o . o .
```

Yorum: `docs/08_ana_deney_sonuclari.md` §4.
