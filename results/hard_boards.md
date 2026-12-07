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

- hunt_target_plus: r = 0.01
- oracle: r = 0.22
- random: r = 0.02

**2. Zor tahtaları ne ayırıyor?**

| Özellik | En kolay %5 | Bütün tahtalar | En zor %5 | Atış ile korelasyon |
|---|---:|---:|---:|---:|
| Bitişik gemi çifti | 1.38 | 1.09 | 1.30 | -0.01 |
| Kenardaki gemi hücresi | 2.34 | 4.34 | 4.78 | 0.19 |
| Bütünüyle kenardaki gemi | 0.42 | 1.11 | 1.36 | 0.23 |
| **Atış (olasılıksal ajan)** | 18.6 | 29.4 | 42.2 | – |

**3. Zaman nerede kaybediliyor?** Son bulunan geminin uzunluğu ve son gemiye ilk isabetin kaçıncı atışta geldiği (olasılıksal ajan, yeniden oynatma):

| Grup | Son gemi 2'lik | Son gemi 3'lik | Son gemi 4'lik | Son gemi bulunduğu atış | Son gemiyi bitirmek |
|---|---:|---:|---:|---:|---:|
| En zor %5 (50 tahta) | %100 | %0 | %0 | 41.0 | 1.1 atış |
| Rastgele 200 tahta | %50 | %44 | %6 | 26.8 | 2.4 atış |

En zor tahta (`2026:8x8:760`, 46 atış, 34 ıskalama; son bulunan gemi 2'lik, 45. atışta):

```
     A B C D E F G H
  1  . o # # # o . o
  2  o . o o . o o .
  3  o o o . o . o o
  4  . o . o . o . o
  5  o . o o o . o o
  6  . o o # # # # #
  7  o o # # o . o #
  8  o . o o . o . #
```

## 10x10

**1. Zor tahta herkes için zor mu?** Olasılıksal ajanın atış sayısının aynı tahtalarda diğer ajanlarla korelasyonu:

- hunt_target_plus: r = -0.02
- oracle: r = 0.15
- random: r = 0.01

**2. Zor tahtaları ne ayırıyor?**

| Özellik | En kolay %5 | Bütün tahtalar | En zor %5 | Atış ile korelasyon |
|---|---:|---:|---:|---:|
| Bitişik gemi çifti | 1.68 | 1.37 | 1.48 | 0.00 |
| Kenardaki gemi hücresi | 3.28 | 5.04 | 5.16 | 0.15 |
| Bütünüyle kenardaki gemi | 0.64 | 1.16 | 1.24 | 0.18 |
| **Atış (olasılıksal ajan)** | 29.4 | 45.4 | 65.1 | – |

**3. Zaman nerede kaybediliyor?** Son bulunan geminin uzunluğu ve son gemiye ilk isabetin kaçıncı atışta geldiği (olasılıksal ajan, yeniden oynatma):

| Grup | Son gemi 2'lik | Son gemi 3'lik | Son gemi 4'lik | Son gemi 5'lik | Son gemi bulunduğu atış | Son gemiyi bitirmek |
|---|---:|---:|---:|---:|---:|---:|
| En zor %5 (50 tahta) | %100 | %0 | %0 | %0 | 63.9 | 1.2 atış |
| Rastgele 200 tahta | %53 | %36 | %8 | %3 | 43.5 | 2.3 atış |

En zor tahta (`2026:10x10:329`, 72 atış, 55 ıskalama; son bulunan gemi 2'lik, 71. atışta):

```
     A B C D E F G H I J
  1  o o . o o o # # # o
  2  . o o . o . o o # .
  3  o . o o . o # . # o
  4  . o o . o o # # # .
  5  o o . o o . # # # o
  6  . o o . o o # # o .
  7  o o . o o o o . o o
  8  o . o . o . # # # .
  9  o o o o . o o . o o
 10  . o . o o . o o o .
```

Yorum: `docs/08_ana_deney_sonuclari.md` §4.
