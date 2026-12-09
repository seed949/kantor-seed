# Skema statistik.json — Kantor Seed

File `statistik.json` di root repo ini adalah **satu sumber angka** untuk semua
channel Seed. File ini ditulis oleh skrip (bukan tangan) sebisa mungkin; angka
yang tidak punya sumber otomatis ditulis `null` + catatan jujur — **tidak
pernah dikarang**.

Contoh isi terakhir: periode 2026-12-03 s.d. 2026-12-09, diperbarui 2026-12-09.

## Struktur

```json
{
  "meta": { "periode": "...", "diperbarui": "YYYY-MM-DD", "sumber": "..." },
  "channels": {
    "threads-bujeel01": { ... },
    "threads-masbud94": { ... },
    "youtube-seedtv": { "catatan": "..." },
    "pinterest": { "catatan": "..." },
    "tiktok-seed10270": { "catatan": "..." },
    "adobe-stock": { "catatan": "..." }
  }
}
```

## meta

| Field | Isi | Sumber |
|---|---|---|
| `periode` | Rentang tanggal yang diukur, format `YYYY-MM-DD s.d. YYYY-MM-DD` (WIB) | Argumen skrip (`--start-date` / `--end-date`); default 7 hari terakhir |
| `diperbarui` | Tanggal file ini terakhir ditulis (`YYYY-MM-DD`, WIB) | Skrip, dari jam sistem zona Asia/Jakarta |
| `sumber` | Alat yang mengambil data Threads | `threads-cli insights-overview` |

## channels.threads-bujeel01 / threads-masbud94

Akun: `@bujeel01` (id `17841469729262230`, Shopee / Indonesia) dan
`@masbud.94` (id `17841453863772171`, Amazon / English).
Sumber semua field: `threads-cli insights-overview --sections all`
+ `threads-cli profile-threads` + `threads-cli accounts`.

| Field | Arti | Sumber |
|---|---|---|
| `followers` | Jumlah follower saat ini | `accounts` (`follower_count`) |
| `posts_periode` | Jumlah postingan akun itu dalam periode (halaman pertama, maks. 50) | `profile-threads --since/--until`, dihitung dari baris yang kembali |
| `likes` | Total like yang diterima semua postingan dalam periode | `engagement_summary.likes.total` |
| `replies_diterima` | Total balasan yang diterima dalam periode | `engagement_summary.replies.total` |
| `reposts` | Total repost dalam periode | `engagement_summary.reposts.total` |
| `quotes` | Total quote post dalam periode | `engagement_summary.quotes.total` |
| `views` | Total views dalam periode | `engagement_summary.views.total` |
| `net_followers` | Pertambahan follower bersih dalam periode (bisa 0/negatif) | `engagement_summary.net_followers.value` |
| `catatan` | Periode, perubahan % vs periode sebelumnya (dari Threads), dan kekurangan data | Dibangun skrip dari `engagement_summary.*.pct_change` |

Catatan penting:

- **Views/likes/replies di sini adalah angka agregat periode dari Threads**,
  bukan jumlah dari postingan satu per satu — keduanya bisa berbeda sedikit
  karena cara Threads menghitungnya.
- **Perubahan % bisa menyesatkan di akun kecil.** Contoh nyata 3–9 Des 2026:
  views @masbud.94 naik +676% — itu karena periode sebelumnya hampir nol
  (akun baru aktif 7 Des), bukan karena ledakan besar. Selalu baca angka
  absolutnya (365 views) bersama persennya.
- **Demografi followers tidak tersedia** untuk akun sekecil ini (Threads
  mengembalikan `null`) — dicatat, bukan diisi asal.
- Kalau `insights-overview` gagal (mis. HTTP 429 atau binding akun), semua
  field metrik jadi `null` dan `catatan` berisi pesan error sebenarnya.
  Perintah **tidak diulang** — aturan rate limit Threads: 429 = berhenti.

## channels.youtube-seedtv / pinterest / tiktok-seed10270 / adobe-stock

Channel-channel ini **belum punya sumber API otomatis** di Fase 5, jadi hanya
berisi `catatan`. Isi catatan saat ini:

| Channel | Catatan | Kapan jadi angka |
|---|---|---|
| `youtube-seedtv` | butuh OAuth Fase 4 — belum tersedia | Setelah Seed menyelesaikan OAuth proyek Google Cloud yang sama dengan Fase 4 (lihat `analitik-youtube-spec.md`) |
| `pinterest` | belum ada sumber API — dicatat manual | Mingguan, dari angka yang terlihat di aplikasi Pinterest |
| `tiktok-seed10270` | tidak ada API mudah — dicatat manual | Mingguan, dari angka yang terlihat di aplikasi TikTok |
| `adobe-stock` | dicek manual lewat browser — In review 23 per 9 Des 19:05 WIB | Harian/mingguan, dari tab Contributor Adobe Stock di browser |

Saat salah satu channel sudah punya sumber otomatis, tambahkan field metriknya
di sini (dengan sumber yang jelas) dan perbarui dokumen ini — jangan ubah
nama channel yang sudah ada supaya dashboard Fase 2 tidak rusak.

## Cara update

| Channel | Cara | Seberapa sering |
|---|---|---|
| Threads (@bujeel01, @masbud.94) | `python3 skrip/threads_insights.py` dari root repo (boleh tambah `--start-date` / `--end-date`) | **Harian** (periode default 7 hari terakhir, jadi tiap run menggeser jendela 7 hari) |
| YouTube | Belum bisa — tunggu OAuth Fase 4 | Mingguan, setelah OAuth tersedia |
| Pinterest / TikTok / Adobe Stock | Manual: edit field `catatan` di `statistik.json` dengan angka + tanggal cek yang sebenarnya | **Mingguan** (Adobe boleh harian saat ada batch upload) |

Aturan update:

1. **Jangan edit angka Threads dengan tangan** — selalu lewat skrip, supaya
   sumbernya jelas dan tidak ada angka karangan.
2. **Jangan jalankan skrip berkali-kali dalam sehari** — Threads punya
   scraping protection; sekali sehari sudah cukup, dan jangan polling.
3. Kalau skrip kena 429, **berhenti** dan biarkan `statistik.json` berisi
   catatan error hari itu; coba lagi besok.
4. Setelah update, `git add statistik.json` + commit (koordinator yang push).
