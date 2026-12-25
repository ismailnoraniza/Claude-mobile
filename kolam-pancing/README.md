# Kolam Pancing Kampung

Game TikTok LIVE: penonton taip `pancing` (atau `p`) untuk join.

## Test (tanpa live)
Buka `index.html` dengan Chrome. Guna butang di "Panel test". Tekan `H` untuk sorok panel.

## Sambung ke live
1. Buka TikFinity Desktop App di PC yang sama, sambungkan username TikTok.
2. Buka game. Status di panel akan jadi `TikFinity: SAMBUNG`.
3. OBS: Sources > Browser > Local file > pilih `index.html`, saiz 1920 x 1080 (landscape),
   dan tanda "Control audio via OBS". Panel test boleh disorok dengan `index.html?live=1`
   (guna URL `file:///.../index.html?live=1`, tanpa tanda "Local file").

## Gift
| Coin | Kesan |
|---|---|
| 1-9 | Dedak, ikan makan lebih cepat (30s) |
| 10-99 | Hujan, ikan jarang lebih kerap (45s) |
| 100+ | Ikan Raja, semua yang memancing dapat ikan jarang/legenda |

500 like = Kolam Mengamuk (30s).

## Suara
6 ayat (ElevenLabs, suara "Hafiz") dalam folder `suara/`, sudah dimasukkan dalam `index.html`.
Untuk tukar: ganti fail mp3 dengan nama sama, kemudian jalankan `python3 suara.py`.

## Versi menegak (TikTok)
`menegak.html`, saiz 1080 x 1920, 9 tempat duduk. Fungsi sama seperti `index.html`.
