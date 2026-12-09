#!/usr/bin/env python3
"""Upload video ke YouTube via YouTube Data API v3 — Kantor Seed (Fase 4).

Channel: SeedTV ID (serial drama "Suamiku Selingkuh dengan Sepupuku Sendiri").
Playlist serial: https://www.youtube.com/playlist?list=PLETZ1NB67X6A

CARA PAKAI (semua perintah dari dalam folder kantor-seed):
    # 1) Dry-run (DEFAULT — aman, tanpa panggilan API, tanpa kredensial):
    python3 skrip/upload_youtube.py --item-id drama-ep9-sesudah-curhat \
        --video /path/ke/ep9-final.mp4

    # 2) Dry-run + tambah ke playlist serial:
    python3 skrip/upload_youtube.py --item-id drama-ep9-sesudah-curhat \
        --video /path/ke/ep9-final.mp4 --playlist-id PLETZ1NB67X6A

    # 3) Upload NYATA (hanya sesudah Seed menyetujui, dan file persetujuan ada):
    python3 skrip/upload_youtube.py --item-id drama-ep9-sesudah-curhat \
        --video /path/ke/ep9-final.mp4 --live \
        --approval-file /path/ke/persetujuan-ep9.json

ATURAN KEAMANAN (mengikat, jangan diubah sembarangan):
- Mode default adalah DRY-RUN: hanya validasi + cetak ringkasan request yang
  AKAN dikirim, lalu berhenti. TIDAK ada panggilan API apa pun.
- Upload nyata HANYA kalau ada flag --live DAN --approval-file yang valid.
  File persetujuan adalah JSON berisi minimal:
      {"item_id": "drama-ep9-sesudah-curhat",
       "tanggal": "2026-12-10",
       "persetujuan": "Seed setuju upload Ep 9 sebagai private, 10 Des 2026"}
  Tanpa keduanya, skrip MENOLAK jalan.
- privacyStatus SELALU "private" (lihat konstanta PRIVACY_STATUS di bawah).
  Proyek Google Cloud Seed BELUM terverifikasi Google, jadi API hanya boleh
  upload sebagai private. Seed mengubahnya ke publik manual di YouTube Studio.
- Token OAuth TIDAK disimpan di repo ini. Lokasi token diambil dari environment:
      KANTOR_YT_TOKEN_FILE         (default ~/.config/kantor-seed/youtube_token.json)
      KANTOR_YT_CLIENT_SECRET_FILE (default ~/.config/kantor-seed/client_secret.json)
  Kedua file itu DI LUAR repo (repo ini PUBLIK). Jangan pernah hardcode token,
  secret, atau client id di file mana pun di repo ini.

KUOTA (YouTube Data API v3, kuota default proyek gratis):
- 10.000 unit/hari. 1x videos.insert (upload) = 1.600 unit -> maks ~6 upload/hari.
  Kebutuhan Seed hanya 1-2 upload/hari, jadi kuota cukup. Kalau kena
  403 quotaExceeded, skrip berhenti dengan pesan jelas — coba lagi besok.

HANYA standard library Python 3 (urllib, json, argparse, os, mimetypes).
Tidak butuh pip install apa pun.
"""

import argparse
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

# ---------------------------------------------------------------------------
# KONSTANTA KEAMANAN — JANGAN UBAH TANPA PERSETUJUAN SEED
# ---------------------------------------------------------------------------
# Proyek Google Cloud Seed BELUM terverifikasi Google. Proyek yang belum
# terverifikasi HANYA boleh upload video sebagai private lewat API.
# Karena itu privacyStatus DIKUNCI ke "private": skrip menolak nilai lain.
# Seed mengubah video ke publik secara manual di YouTube Studio sesudah
# upload selesai (itu juga momen persetujuan publiknya).
PRIVACY_STATUS = "private"

# Status item di konten-bank.json yang BOLEH diupload.
# "terposting" ditolak (sudah naik, jangan dobel); "ide"/"naskah" ditolak
# (belum ada videonya).
STATUS_BOLEH_UPLOAD = ("produksi", "antre")

# Kuota YouTube Data API v3 (default proyek gratis, per hari).
QUOTA_HARIAN_UNIT = 10_000
BIAYA_UPLOAD_UNIT = 1_600

API_BASE = "https://www.googleapis.com"
UPLOAD_BASE = "https://www.googleapis.com/upload/youtube/v3/videos"

DEFAULT_TOKEN_FILE = os.path.expanduser("~/.config/kantor-seed/youtube_token.json")
DEFAULT_CLIENT_SECRET_FILE = os.path.expanduser(
    "~/.config/kantor-seed/client_secret.json"
)

# Batas ukuran file yang masih wajar untuk Shorts drama Seed (2 menit, 1080p).
# Bukan batas YouTube (128 GB) — hanya peringatan dini kalau file janggal.
MAX_WAJAR_BYTES = 2 * 1024 * 1024 * 1024  # 2 GB


def gagal(pesan, kode=1):
    """Cetak error ke stderr lalu keluar dengan kode gagal."""
    print(f"ERROR: {pesan}", file=sys.stderr)
    sys.exit(kode)


def muat_konten_bank(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        gagal(f"File konten-bank tidak ditemukan: {path}")
    except json.JSONDecodeError as e:
        gagal(f"File konten-bank rusak (bukan JSON valid): {path} — {e}")
    items = data.get("items")
    if not isinstance(items, list):
        gagal(f"File konten-bank tidak punya daftar 'items': {path}")
    return data, items


def cari_item(items, item_id):
    for item in items:
        if item.get("id") == item_id:
            return item
    return None


def cari_file_video(item, video_arg):
    """Tentukan file video: argumen --video diutamakan, lalu field di item.

    Mengembalikan path string, atau None kalau tidak ada sumber file sama sekali.
    """
    if video_arg:
        return video_arg
    detail = item.get("detail") or {}
    for kunci in ("file_lokal", "file_video", "video", "file"):
        nilai = detail.get(kunci)
        if isinstance(nilai, str) and nilai.strip():
            return os.path.expanduser(nilai.strip())
    return None


def validasi_video(path_video):
    """Validasi file video. Mengembalikan (ukuran_bytes, mime) atau gagal."""
    if not path_video:
        gagal(
            "File video TIDAK DITEMUKAN: tidak ada --video dan item di "
            "konten-bank.json tidak punya field file video "
            "(detail.file_lokal / file_video). Tentukan file videonya dulu, "
            "misal: --video ~/workspace/.../ep9-final.mp4"
        )
    path_video = os.path.expanduser(path_video)
    if not os.path.isfile(path_video):
        gagal(
            f"File video TIDAK DITEMUKAN: {path_video}\n"
            "       (File belum ada — mungkin episode belum diunduh/digabung. "
            "Dry-run berhenti di sini, bukan crash tanpa pesan.)"
        )
    ukuran = os.path.getsize(path_video)
    if ukuran == 0:
        gagal(f"File video kosong (0 byte): {path_video}")
    mime, _ = mimetypes.guess_type(path_video)
    if mime not in ("video/mp4", "video/quicktime", "video/x-matroska",
                    "video/webm", "video/x-msvideo"):
        # Bukan penolakan keras: YouTube menerima banyak format. Tapi MP4
        # adalah yang dipakai Seed; format lain patut dicek dulu.
        print(f"PERINGATAN: format file bukan MP4 yang biasa dipakai "
              f"(terdeteksi: {mime or 'tidak dikenal'}). Lanjut, tapi cek "
              f"dulu apakah YouTube menerima format ini.")
    if ukuran > MAX_WAJAR_BYTES:
        print(f"PERINGATAN: file sangat besar ({ukuran / 1e9:.2f} GB). "
              f"Upload resumable tetap jalan, tapi akan lama.")
    return path_video, ukuran, mime


def bangun_metadata(item, args):
    """Bangun metadata videos.insert dari item konten-bank.

    Mengembalikan dict metadata (snippet + status) atau gagal.
    """
    judul = (item.get("judul") or "").strip()
    if not judul:
        gagal(f"Item {item.get('id')} tidak punya 'judul' di konten-bank.json.")
    if len(judul) > 100:
        print(f"PERINGATAN: judul {len(judul)} karakter, melebihi batas "
              f"YouTube (100). Dipotong jadi 100 karakter.")
        judul = judul[:100]

    # Deskripsi: judul + info serial + link playlist + catatan item.
    baris = [judul]
    if item.get("channel") == "youtube-seedtv":
        baris.append("")
        baris.append("Serial drama keluarga: Suamiku Selingkuh dengan "
                     "Sepupuku Sendiri — SeedTV ID.")
        playlist = item.get("link") or ""
        if playlist:
            baris.append(f"Playlist serial: {playlist}")
    catatan = (item.get("catatan") or "").strip()
    if catatan:
        baris.append("")
        baris.append(catatan[:500])
    deskripsi = "\n".join(baris)
    if len(deskripsi) > 5000:
        deskripsi = deskripsi[:5000]

    tags = ["drama keluarga", "drama indonesia", "drama shorts",
            "seedtv", "suamiku selingkuh dengan sepupuku sendiri"]
    detail = item.get("detail") or {}
    if isinstance(detail.get("tags"), list):
        tags = [str(t) for t in detail["tags"] if str(t).strip()][:30]

    metadata = {
        "snippet": {
            "title": judul,
            "description": deskripsi,
            "tags": tags,
            "categoryId": args.category_id,
            "defaultLanguage": "id",
            "defaultAudioLanguage": "id",
        },
        "status": {
            # DIKUNCI "private" — lihat PRIVACY_STATUS di atas.
            "privacyStatus": PRIVACY_STATUS,
            "selfDeclaredMadeForKids": False,
        },
    }
    return metadata


def validasi_privacy(metadata):
    """Tolak metadata yang privacyStatus-nya bukan 'private'."""
    nilai = metadata.get("status", {}).get("privacyStatus")
    if nilai != PRIVACY_STATUS:
        gagal(
            f"privacyStatus '{nilai}' DITOLAK. Skrip ini hanya mengizinkan "
            f"'{PRIVACY_STATUS}' karena proyek Google Cloud Seed belum "
            f"terverifikasi Google. Ubah ke publik manual di YouTube Studio."
        )


def baca_persetujuan(path, item_id):
    """Baca + validasi file persetujuan JSON. Gagal kalau tidak valid."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        gagal(f"File persetujuan tidak ditemukan: {path}")
    except json.JSONDecodeError as e:
        gagal(f"File persetujuan rusak (bukan JSON valid): {path} — {e}")
    if not isinstance(data, dict):
        gagal("File persetujuan harus berupa objek JSON.")
    if data.get("item_id") != item_id:
        gagal(
            f"File persetujuan untuk item '{data.get('item_id')}', "
            f"bukan untuk '{item_id}'. Persetujuan harus spesifik per item."
        )
    if not str(data.get("tanggal") or "").strip():
        gagal("File persetujuan harus berisi 'tanggal' (misal 2026-12-10).")
    if not str(data.get("persetujuan") or "").strip():
        gagal("File persetujuan harus berisi 'persetujuan' (catatan Seed).")
    return data


def muat_token():
    """Baca token OAuth dari file di luar repo (env KANTOR_YT_TOKEN_FILE).

    File token berisi: access_token, refresh_token, client_id,
    client_secret, token_uri, expiry (ISO). Tidak ada nilai yang di-hardcode.
    """
    token_file = os.environ.get("KANTOR_YT_TOKEN_FILE") or DEFAULT_TOKEN_FILE
    if not os.path.isfile(token_file):
        gagal(
            f"File token OAuth tidak ditemukan: {token_file}\n"
            "       Token dibuat saat Seed menjalankan otorisasi di HP-nya "
            "(lihat panduan-setup-api.md bagian A). "
            "Jalur bisa diubah lewat env KANTOR_YT_TOKEN_FILE."
        )
    try:
        with open(token_file, "r", encoding="utf-8") as f:
            token = json.load(f)
    except json.JSONDecodeError as e:
        gagal(f"File token rusak (bukan JSON valid): {token_file} — {e}")
    if not token.get("access_token"):
        gagal(f"File token tidak berisi 'access_token': {token_file}")
    return token, token_file


def segarkan_token(token):
    """Tukar refresh_token dengan access_token baru (OAuth2 Google)."""
    if not token.get("refresh_token"):
        gagal("Token tidak punya refresh_token — Seed harus otorisasi ulang "
              "(lihat panduan-setup-api.md bagian A).")
    client_secret_file = (os.environ.get("KANTOR_YT_CLIENT_SECRET_FILE")
                          or DEFAULT_CLIENT_SECRET_FILE)
    client_id = token.get("client_id")
    client_secret = token.get("client_secret")
    if not (client_id and client_secret) and os.path.isfile(client_secret_file):
        try:
            with open(client_secret_file, "r", encoding="utf-8") as f:
                rahasia = json.load(f)
            aplikasi = rahasia.get("installed") or rahasia.get("web") or {}
            client_id = client_id or aplikasi.get("client_id")
            client_secret = client_secret or aplikasi.get("client_secret")
        except (json.JSONDecodeError, OSError):
            pass
    if not (client_id and client_secret):
        gagal("client_id/client_secret tidak ditemukan — periksa file token "
              "dan file client secret (lihat panduan-setup-api.md).")
    data = urllib.parse.urlencode({
        "client_id": client_id,
        "client_secret": client_secret,
        "refresh_token": token["refresh_token"],
        "grant_type": "refresh_token",
    }).encode("utf-8")
    req = urllib.request.Request(
        token.get("token_uri", "https://oauth2.googleapis.com/token"),
        data=data, method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            baru = json.load(resp)
    except urllib.error.HTTPError as e:
        gagal(f"Gagal menyegarkan token (HTTP {e.code}): {e.read()[:300]!r}. "
              "Seed mungkin perlu otorisasi ulang.")
    token["access_token"] = baru["access_token"]
    return token


def panggil_api(method, url, token, data=None, headers=None):
    """Satu panggilan HTTP ke Google API dengan penanganan error kuota."""
    hdrs = dict(headers or {})
    hdrs["Authorization"] = f"Bearer {token['access_token']}"
    req = urllib.request.Request(url, data=data, method=method, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        badan = e.read().decode("utf-8", "replace")
        if e.code == 403 and "quotaExceeded" in badan:
            gagal(
                "KUOTA YOUTUBE HABIS (403 quotaExceeded): kuota harian "
                f"{QUOTA_HARIAN_UNIT} unit sudah terpakai. 1 upload = "
                f"{BIAYA_UPLOAD_UNIT} unit (~6 upload/hari). "
                "Berhenti — coba lagi besok. Video TIDAK ter-upload."
            )
        if e.code == 401:
            gagal("Token ditolak (401 Unauthorized). Token mungkin kedaluwarsa "
                  "dan refresh gagal — Seed perlu otorisasi ulang.")
        gagal(f"Panggilan API gagal (HTTP {e.code}): {badan[:500]}")


def upload_live(path_video, ukuran, metadata, token, playlist_id):
    """Upload nyata (hanya dipanggil sesudah --live + persetujuan valid)."""
    url_awal = f"{UPLOAD_BASE}?uploadType=resumable&part=snippet,status"
    hdrs = {
        "Authorization": f"Bearer {token['access_token']}",
        "Content-Type": "application/json; charset=UTF-8",
        "X-Upload-Content-Length": str(ukuran),
        "X-Upload-Content-Type": "video/mp4",
    }
    req = urllib.request.Request(url_awal, data=json.dumps(metadata).encode(),
                                 method="POST", headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            lokasi = resp.headers.get("Location")
    except urllib.error.HTTPError as e:
        badan = e.read().decode("utf-8", "replace")
        if e.code == 403 and "quotaExceeded" in badan:
            gagal("KUOTA YOUTUBE HABIS (403 quotaExceeded): kuota harian "
                  f"{QUOTA_HARIAN_UNIT} unit sudah terpakai. Coba lagi besok.")
        gagal(f"Gagal memulai upload (HTTP {e.code}): {badan[:500]}")
    if not lokasi:
        gagal("Google tidak mengembalikan URL sesi upload (header Location "
              "kosong). Upload dibatalkan.")

    # Langkah 2 — kirim file per chunk 8 MB.
    chunk = 8 * 1024 * 1024
    terunggah = 0
    video_id = None
    with open(path_video, "rb") as f:
        while terunggah < ukuran:
            potongan = f.read(chunk)
            akhir = terunggah + len(potongan) - 1
            hdrs2 = {
                "Authorization": f"Bearer {token['access_token']}",
                "Content-Type": "video/mp4",
                "Content-Length": str(len(potongan)),
                "Content-Range": f"bytes {terunggah}-{akhir}/{ukuran}",
            }
            req2 = urllib.request.Request(lokasi, data=potongan,
                                          method="PUT", headers=hdrs2)
            try:
                with urllib.request.urlopen(req2, timeout=300) as resp2:
                    hasil = json.load(resp2)
                    video_id = hasil.get("id")
                    print(f"UPLOAD SELESAI — video id: {video_id}")
                    print(f"URL (private): "
                          f"https://www.youtube.com/watch?v={video_id}")
            except urllib.error.HTTPError as e:
                if e.code == 308:
                    # Resume Incomplete — lanjut chunk berikutnya.
                    terunggah += len(potongan)
                    continue
                badan = e.read().decode("utf-8", "replace")
                if e.code == 403 and "quotaExceeded" in badan:
                    gagal("KUOTA YOUTUBE HABIS di tengah upload "
                          "(403 quotaExceeded). Coba lagi besok.")
                gagal(f"Upload chunk gagal (HTTP {e.code}): {badan[:500]}")
            terunggah += len(potongan)
    if video_id is None:
        gagal("Upload selesai dikirim tapi Google tidak mengembalikan id video. "
              "Cek YouTube Studio — video mungkin sudah naik sebagai private.")
    if playlist_id and video_id:
        tambah_ke_playlist(token, playlist_id, video_id)
    return video_id


def tambah_ke_playlist(token, playlist_id, video_id):
    """Tambahkan video ke playlist (1 panggilan playlistItems.insert = 50 unit)."""
    badan = json.dumps({
        "snippet": {
            "playlistId": playlist_id,
            "resourceId": {"kind": "youtube#video", "videoId": video_id},
        }
    }).encode("utf-8")
    status, resp = panggil_api(
        "POST", f"{API_BASE}/youtube/v3/playlistItems?part=snippet",
        token, data=badan,
        headers={"Content-Type": "application/json; charset=UTF-8"},
    )
    print(f"Video ditambahkan ke playlist {playlist_id} (HTTP {status}).")


def main():
    parser = argparse.ArgumentParser(
        description="Upload video ke YouTube (SeedTV ID) via YouTube Data API v3. "
                    "Default: DRY-RUN (validasi saja, tanpa panggilan API).")
    parser.add_argument("--item-id", required=True,
                        help="id item di konten-bank.json, misal drama-ep9-sesudah-curhat")
    parser.add_argument("--video",
                        help="path file video (MP4). Kalau kosong, diambil dari "
                             "detail.file_lokal di item konten-bank.")
    parser.add_argument("--konten-bank", default=None,
                        help="path konten-bank.json (default: ../konten-bank.json "
                             "relatif dari file skrip ini)")
    parser.add_argument("--playlist-id",
                        help="id playlist YouTube untuk ditambahkan sesudah upload "
                             "(serial drama: PLETZ1NB67X6A)")
    parser.add_argument("--category-id", default="24",
                        help="categoryId YouTube (default 24 = Entertainment)")
    parser.add_argument("--live", action="store_true",
                        help="UPLOAD NYATA. Wajib disertai --approval-file.")
    parser.add_argument("--approval-file",
                        help="path file JSON persetujuan Seed "
                             "(item_id + tanggal + persetujuan). Wajib untuk --live.")
    args = parser.parse_args()

    konten_bank = args.konten_bank
    if not konten_bank:
        konten_bank = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "..", "konten-bank.json")
    _, items = muat_konten_bank(konten_bank)
    item = cari_item(items, args.item_id)
    if item is None:
        gagal(f"Item '{args.item_id}' tidak ditemukan di {konten_bank}.")
    if item.get("channel") != "youtube-seedtv":
        gagal(f"Item '{args.item_id}' channel-nya '{item.get('channel')}', "
              "bukan 'youtube-seedtv'. Skrip ini hanya untuk SeedTV ID.")
    status = item.get("status")
    if status not in STATUS_BOLEH_UPLOAD:
        gagal(f"Item '{args.item_id}' berstatus '{status}'. Hanya status "
              f"{STATUS_BOLEH_UPLOAD} yang boleh diupload "
              "(sudah terposting = jangan dobel; ide/naskah = belum ada video).")

    path_video, ukuran, mime = validasi_video(cari_file_video(item, args.video))
    metadata = bangun_metadata(item, args)
    validasi_privacy(metadata)

    # ---- Ringkasan request yang AKAN dikirim (dry-run maupun live) ----
    print("=" * 64)
    print("YOUTUBE UPLOAD — RINGKASAN REQUEST")
    print("=" * 64)
    print(f"Item          : {args.item_id} (status: {status})")
    print(f"Judul         : {metadata['snippet']['title']} "
          f"({len(metadata['snippet']['title'])} karakter, maks 100)")
    print(f"Deskripsi     : {len(metadata['snippet']['description'])} karakter")
    print(f"Tags          : {', '.join(metadata['snippet']['tags'])}")
    print(f"Category      : {args.category_id} | Bahasa: id")
    print(f"privacyStatus : {metadata['status']['privacyStatus']} "
          f"(DIKUNCI — proyek belum terverifikasi Google)")
    print(f"File video    : {path_video}")
    print(f"Ukuran        : {ukuran:,} byte ({ukuran / 1e6:.1f} MB) | {mime or 'tipe tidak dikenal'}")
    print(f"Playlist      : {args.playlist_id or '(tidak ditambahkan)'}")
    print(f"Biaya kuota   : {BIAYA_UPLOAD_UNIT} unit upload"
          f"{' + 50 unit playlist' if args.playlist_id else ''} "
          f"dari {QUOTA_HARIAN_UNIT} unit/hari (~6 upload/hari)")
    print(f"Endpoint      : POST {UPLOAD_BASE}?uploadType=resumable&part=snippet,status")
    print("=" * 64)

    if not args.live:
        print("DRY-RUN: validasi lolos. TIDAK ada panggilan API, TIDAK ada "
              "upload. Tambahkan --live + --approval-file untuk upload nyata.")
        return 0

    # ---- Mode live: butuh persetujuan eksplisit ----
    if not args.approval_file:
        gagal("Mode --live WAJIB disertai --approval-file (JSON persetujuan "
              "Seed: item_id + tanggal + persetujuan). Upload DITOLAK.")
    persetujuan = baca_persetujuan(args.approval_file, args.item_id)
    print(f"Persetujuan OK: {persetujuan['tanggal']} — "
          f"{persetujuan['persetujuan'][:120]}")

    token, token_file = muat_token()
    print(f"Token dibaca dari: {token_file} (di luar repo, tidak di-hardcode)")
    # Segarkan access_token kalau ada refresh_token (murah, tanpa kuota).
    if token.get("refresh_token"):
        try:
            token = segarkan_token(token)
            print("Access token disegarkan.")
        except SystemExit:
            raise
        except Exception as e:  # noqa: BLE001 — lanjut pakai token lama
            print(f"PERINGATAN: gagal menyegarkan token ({e}); "
                  f"lanjut dengan access_token yang ada.")

    video_id = upload_live(path_video, ukuran, metadata, token, args.playlist_id)
    print("SELESAI. Ingat: video masih PRIVATE. Seed ubah ke publik manual "
          "di YouTube Studio.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
