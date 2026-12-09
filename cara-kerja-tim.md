# Cara Kerja Tim — Kantor Seed (Fase 3)

**Tanggal:** 9 Desember 2026
**Leader:** Dorry (kepala produksi)
**Peran:** Agen Riset & Naskah · Agen Produksi · Agen Posting & Analitik
**Sumber acuan:** `~/workspace/riset-kantor-yogi/laporan.md` bagian (c) Fase 3

Dokumen ini menjelaskan cara Dorry sebagai leader membagi tugas ke tiga peran,
dan cara ketiga peran serah-terima lewat perubahan status di `konten-bank.json`.
Ini merapikan pola yang sudah berjalan (Dorry + subagent per tugas) menjadi
tiga peran tetap — **bukan 3 akun terpisah**.

---

## 1. Struktur tim

```
                    Seed (pemilik, pemberi persetujuan akhir)
                             │
                    Dorry — kepala produksi / leader
              membagi tugas · memeriksa hasil · melapor ke Seed
                             │
        ┌────────────────────┼────────────────────┐
        ▼                    ▼                    ▼
 Agen Riset & Naskah   Agen Produksi    Agen Posting & Analitik
 cari ide · tulis       generate ·       draf → kirim (setelah
 naskah · caption ·     rakit · QA       Seed setuju) · cek
 prompt · verifikasi    per frame        komentar · statistik
 produk
```

- **Dorry** adalah satu-satunya yang berbicara langsung dengan Seed dan yang
  memutuskan pembagian tugas. Ketiga peran tidak menghubungi Seed langsung
  dan tidak menghubungi siapa pun di luar tim atas nama Seed.
- **Peran = brief + cron worker + log run**, bukan akun. Satu subagent
  menjalankan satu peran dalam satu penugasan, mengikuti brief di folder
  `agen/`.
- Kalau satu peran butuh hasil peran lain, ia meminta lewat Dorry — bukan
  dengan mengubah langsung pekerjaan peran lain di `konten-bank.json`.

---

## 2. Cara Dorry membagi tugas

1. **Dorry membaca `konten-bank.json`** dan melihat item yang butuh dikerjakan
   (status `ide`, `naskah`, `produksi`, `antre`, atau yang gagal 429 kemarin).
2. **Dorry memilih peran** sesuai status item (lihat alur di bagian 3) dan
   menulis penugasan — apa yang dikerjakan, item mana (`id`), batasannya apa.
   Penugasan dicatat di `penugasan-awal.md` (untuk penugasan pertama) dan
   selanjutnya di log run / penugasan berkala.
3. **Peran bekerja sesuai brief-nya** (`agen/agen-*.md`) dan menulis log run
   (lihat bagian 5).
4. **Peran mengembalikan hasil ke Dorry** — bukan langsung ke Seed — dengan
   laporan: apa yang selesai, apa yang gagal, apa yang butuh Seed.
5. **Dorry memeriksa hasil** sebelum diteruskan:
   - Naskah/draf: dibaca dulu — apakah melanggar aturan Seed (harga, klaim
     "aku pakai", "link shopee")? Kalau melanggar, kembalikan untuk diperbaiki.
   - Hasil produksi: dicek klaim QA-nya — **jangan terima klaim "sudah cocok"
     tanpa bukti visual sendiri** (cek frame/file aslinya).
   - Kiriman: dipastikan ada persetujuan fresh Seed + hasil baca-balik.
6. **Dorry yang mengajukan ke Seed** (draf untuk persetujuan, hasil untuk
   keputusan, laporan mingguan). Peran tidak mengajukan sendiri.

### Prinsip pembagian tugas

- **Satu item, satu peran aktif.** Jangan dua peran mengerjakan item yang sama
  di saat yang sama.
- **Tugas mengikuti status, bukan orang.** Siapa pun yang menjalankan peran
  Riset & Naskah mengerjakan semua item status `ide`; begitu seterusnya.
- **Tugas nyata dulu, tugas baru kemudian.** Penugasan awal (lihat
  `penugasan-awal.md`) menghabiskan pekerjaan yang sedang berjalan sebelum
  menambah ide baru.
- **Gratis dan tanpa risiko rugi.** Semua penugasan mengikuti garis Seed:
  persiapan, riset, dan eksekusi gratis langsung jalan; tidak ada pembayaran,
  deposit, atau fee tanpa persetujuan Seed.
- **Kualitas di atas jumlah.** Lebih baik sedikit tapi benar daripada banyak
  asal jadi (aturan Seed 9 Des 11:31 WIB).

---

## 3. Alur status di konten-bank.json (serah terima antar peran)

Satu-satunya "ruang diskusi" tim adalah `konten-bank.json` + log run.
Peran serah-terima dengan **mengubah status item** — bukan dengan chat.

```
 ide ──→ naskah ──→ produksi ──→ antre ──→ terposting
  │         │            │           │           │
  │    Riset &     Produksi    Produksi   Posting &
  │    Naskah                  (siap)    Analitik
  │                                     (setelah
  │                                      Seed setuju)
  └──────────────────────────────────────────────────→ gagal
                    (keluar alur — hanya Dorry yang memutuskan)
```

| Status | Arti | Siapa yang menulis | Syarat pindah |
|---|---|---|---|
| `ide` | Ide tercatat, belum ditulis | Riset & Naskah (membuat) | Ada `id`, `judul`, `channel`, `jenis`, sumber ide di `catatan` |
| `naskah` | Naskah/draf/prompt selesai, siap diproduksi atau diajukan | Riset & Naskah | `detail.draf` / `detail.sumber_naskah` terisi; produk sudah terverifikasi (ASIN/stok) bila perlu |
| `produksi` | Sedang digenerate/dirakit/di-QA | Produksi | Naskah final diterima; kredit Flow dicek dulu |
| `antre` | Siap posting/unggah, menunggu persetujuan + jadwal Seed | Produksi (hasil jadi) atau Riset & Naskah (draf balasan/komentar link) | File/link hasil ada; QA selesai; draf lengkap tersimpan |
| `terposting` | Sudah terkirim/terunggah dan terverifikasi | Posting & Analitik | Ada persetujuan fresh Seed + `link` + `post_id` + baca-balik |
| `gagal` | **Keluar alur.** Gagal total, tidak dilanjutkan | Hanya Dorry | Alasan gagal dicatat di `catatan`; draf/hasil yang masih berguna tetap disimpan |

### Aturan serah terima

- **Status hanya bergerak maju** (ide → naskah → produksi → antre →
  terposting), kecuali dua hal:
  1. **Kembali satu langkah** bila hasil ditolak: mis. QA Produksi menemukan
     naskah bermasalah → item kembali ke `naskah` dengan catatan apa yang
     harus diperbaiki; draf Posting & Analitik ditolak Seed → kembali ke
     `naskah` untuk ditulis ulang.
  2. **Ke `gagal`** bila tidak bisa dilanjutkan — hanya Dorry yang memutuskan.
- **Tidak ada status yang dilompati.** Item tidak boleh loncat dari `ide`
  langsung ke `antre` (naskah harus ditulis dulu) atau dari `naskah` langsung
  ke `terposting` (produksi/persiapan harus ada dulu).
- **Gagal 429 bukan `gagal`.** Item yang kena HTTP 429 tetap `antre` (atau
  `naskah` untuk draf balasan) dengan `jadwal` retry — bukan `gagal`.
  `gagal` hanya untuk yang benar-benar tidak bisa dilanjutkan (target utas
  dihapus, produk ditarik, generate mustahil setelah 2x regen).
- **Setiap perubahan status dicatat** di `catatan` item (tanggal, siapa,
  kenapa) dan di log run peran yang mengubahnya.
- **Dorry memeriksa antrean tiap pagi** (sebelum run pertama): item apa yang
  `antre` hari ini, mana yang butuh persetujuan Seed, mana yang retry 429.

---

## 4. Aturan bersama yang mengikat semua peran

1. **Seed yang memutuskan, Dorry yang memeriksa, peran yang mengerjakan.**
   Publish/balas Threads dan upload ke akun publik **selalu butuh
   persetujuan fresh Seed** — tidak ada pengecualian, tidak ada "kemarin
   sudah setuju".
2. **Kejujuran spek-saja.** Jangan pernah klaim Seed pakai/beli/coba produk
   affiliate. Jangan pernah tulis harga di Threads. Jangan tulis
   "link shopee" — pakai "cek di sini".
3. **Kena 429 = berhenti.** Jangan coba ulang hari itu, jangan akali.
4. **Jangan mengarang.** ASIN yang belum terverifikasi = belum bisa dipakai.
   Angka yang tidak bisa diambil = "belum tersedia". Klaim "sudah cocok"
   harus disertai bukti visual yang dicek sendiri.
5. **Repo ini publik.** Jangan tulis kata sandi, token, OTP, atau kode klaim
   apa pun di file mana pun di repo ini.
6. **Jangan buka Gmail Seed.** Tidak pernah, tanpa pengecualian.
7. **Jangan sentuh aplikasi Muse Multi HP** dan jangan hidupkan Ruang
   Diskusi di aplikasi itu (Seed sudah perintahkan hapus).
8. **Tidak ada posting/upload nyata tanpa persetujuan; tidak ada pembelian;
   tidak ada pesan ke siapa pun; tidak ada cron baru yang diaktifkan** tanpa
   perintah Dorry/Seed.
9. **Semua draf dan hasil harus tersimpan lengkap** (teks draf, link, post_id)
   di `konten-bank.json` dan/atau log run. Yang tidak tersimpan = hilang.

---

## 5. Format log run yang seragam

Setiap peran menulis log di `~/workspace/kantor-seed/log/`:

| Peran | Nama file log |
|---|---|
| Riset & Naskah | `log/riset-naskah-YYYY-MM-DD-HHMM.md` |
| Produksi | `log/produksi-YYYY-MM-DD-HHMM.md` |
| Posting & Analitik | `log/posting-analitik-YYYY-MM-DD-HHMM.md` |

Contoh: `log/riset-naskah-2026-12-10-0830.md`

**Isi minimal (sama untuk semua peran):**

```markdown
# Log <Peran> — <YYYY-MM-DD HH:MM> WIB
- Item: <id item di konten-bank.json> — <judul>
- Aksi: <apa yang dikerjakan>
- Hasil: <apa yang dihasilkan + path file / link bila ada; status baru item>
- Butuh Seed: <keputusan/persetujuan/aksi Seed yang masih ditunggu, atau "tidak ada">
```

**Tambahan per peran:**
- Riset & Naskah: `Kandidat ditolak` (siapa/apa + alasan) bila ada.
- Produksi: `Akun & kredit` (akun Google, model, kredit sebelum → sesudah),
  `Temuan QA` (per klip/file), `Regen` (apa + prompt perbaikan + jadwal).
- Posting & Analitik: `Persetujuan Seed` (ya — jam + kata persetujuan /
  belum / ditolak), `Cek duplikat/keramaian` (hasil cek utas target),
  `Komentar baru` (siapa + isi singkat + perlu follow-up?).

**Aturan log:**
- Satu run = satu file log. Jangan menumpuk banyak run dalam satu file.
- Log ditulis **di hari yang sama** dengan run-nya — jangan menunda sampai
  besok (draf yang tidak tersimpan hari itu bisa hilang).
- Dorry membaca semua log run sebelum membagi tugas berikutnya.
