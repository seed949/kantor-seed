#!/usr/bin/env python3
"""Posting ke Facebook Page Akun Receh via Facebook Graph API — Kantor Seed (Fase 4).

Page: Akun Receh (page id default 1497552973439451).
PENTING: drama Reels hanya diposting ke Page ini — JANGAN PERNAH ke profil
pribadi Seed. Skrip ini tidak punya jalur posting ke profil pribadi.

CARA PAKAI (semua perintah dari dalam folder kantor-seed):
    # 1) Dry-run teks (DEFAULT — aman, tanpa panggilan API, tanpa token):
    python3 skrip/post_facebook.py --text "Halo, ini draf posting Page Akun Receh."

    # 2) Dry-run dari item konten-bank.json:
    python3 skrip/post_facebook.py --item-id <id-item> --text "teks posting"

    # 3) Dry-run foto / video (file lokal, hanya divalidasi):
    python3 skrip/post_facebook.py --text "Caption foto" --photo /path/ke/foto.jpg
    python3 skrip/post_facebook.py --text "Caption reels" --video /path/ke/reels.mp4

    # 4) Posting NYATA (hanya sesudah Seed menyetujui, dan file persetujuan ada):
    python3 skrip/post_facebook.py --text "teks final" --live \
        --approval-file /path/ke/persetujuan.json

ATURAN KEAMANAN (mengikat, jangan diubah sembarangan):
- Mode default adalah DRY-RUN: hanya validasi + cetak ringkasan request yang
  AKAN dikirim, lalu berhenti. TIDAK ada panggilan API apa pun.
- Posting nyata HANYA kalau ada flag --live DAN --approval-file yang valid.
  File persetujuan adalah JSON berisi minimal:
      {"item_id": "<id-item-atau-teks-bebas>",
       "tanggal": "2026-12-10",
       "persetujuan": "Seed setuju posting ini ke Page Akun Receh, 10 Des 2026"}
  Untuk posting teks bebas tanpa item bank, isi item_id dengan "teks-bebas"
  dan sertakan teksnya di field "teks". Tanpa keduanya, skrip MENOLAK jalan.
- Page id diambil dari environment KANTOR_FB_PAGE_ID
  (default 1497552973439451 = Page Akun Receh).
- Page access token diambil dari environment KANTOR_FB_PAGE_TOKEN.
  Token TIDAK disimpan di repo ini (repo ini PUBLIK) dan TIDAK di-hardcode.
  Token yang dipakai adalah Page access token (bukan user token), supaya
  posting tercatat atas nama Page, bukan atas nama pribadi Seed.
- Beberapa permission Graph API (misal pages_read_engagement, pages_manage_posts)
  mungkin butuh app review dari Meta — lihat panduan-setup-api.md bagian B.
  Kalau API menolak dengan error permission, itu artinya app review belum
  lolos; posting tetap manual dari HP sampai lolos.

HANYA standard library Python 3 (urllib, json, argparse, os, mimetypes, uuid).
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
import uuid

GRAPH_API_VERSION = "v21.0"
GRAPH_BASE = f"https://graph.facebook.com/{GRAPH_API_VERSION}"

DEFAULT_PAGE_ID = "1497552973439451"  # Page Akun Receh

STATUS_BOLEH_POSTING = ("produksi", "antre")

# Batas praktis file (bukan batas resmi Meta — hanya peringatan dini).
MAX_FOTO_BYTES = 10 * 1024 * 1024       # 10 MB
MAX_VIDEO_BYTES = 4 * 1024 * 1024 * 1024  # 4 GB (batas upload video Page)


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


def validasi_file(path, jenis, maks_bytes):
    """Validasi file media lokal. Mengembalikan (path, ukuran, mime)."""
    path = os.path.expanduser(path)
    if not os.path.isfile(path):
        gagal(f"File {jenis} TIDAK DITEMUKAN: {path}\n"
              f"       (File belum ada. Dry-run berhenti di sini, "
              f"bukan crash tanpa pesan.)")
    ukuran = os.path.getsize(path)
    if ukuran == 0:
        gagal(f"File {jenis} kosong (0 byte): {path}")
    mime, _ = mimetypes.guess_type(path)
    if ukuran > maks_bytes:
        print(f"PERINGATAN: file {jenis} {ukuran / 1e6:.1f} MB melewati batas "
              f"praktis {maks_bytes / 1e6:.0f} MB — upload mungkin ditolak Meta.")
    return path, ukuran, mime


def baca_persetujuan(path, item_id, teks):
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
            f"bukan untuk '{item_id}'. Persetujuan harus spesifik per posting."
        )
    if not str(data.get("tanggal") or "").strip():
        gagal("File persetujuan harus berisi 'tanggal' (misal 2026-12-10).")
    if not str(data.get("persetujuan") or "").strip():
        gagal("File persetujuan harus berisi 'persetujuan' (catatan Seed).")
    if item_id == "teks-bebas":
        # Posting tanpa item bank: teks yang disetujui harus sama persis
        # dengan teks yang mau dikirim, supaya tidak ada teks yang lolos
        # tanpa dibaca Seed.
        if (data.get("teks") or "").strip() != (teks or "").strip():
            gagal("File persetujuan 'teks-bebas' harus berisi field 'teks' "
                  "yang SAMA PERSIS dengan --text yang dikirim. Teks di file "
                  "persetujuan berbeda — Seed belum menyetujui teks ini.")
    return data


def bangun_multipart(fields, file_field=None, file_path=None):
    """Bangun body multipart/form-data secara manual (stdlib saja).

    fields: dict teks. file_field: nama field file (misal 'source').
    Mengembalikan (body_bytes, content_type).
    """
    boundary = "----kantor-seed-" + uuid.uuid4().hex
    potongan = []
    for kunci, nilai in fields.items():
        potongan.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{kunci}"\r\n\r\n'
            f"{nilai}\r\n".encode("utf-8")
        )
    if file_field and file_path:
        nama_file = os.path.basename(file_path)
        mime, _ = mimetypes.guess_type(file_path)
        mime = mime or "application/octet-stream"
        with open(file_path, "rb") as f:
            isi = f.read()
        potongan.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{file_field}"; '
            f'filename="{nama_file}"\r\n'
            f"Content-Type: {mime}\r\n\r\n".encode("utf-8") + isi +
            b"\r\n"
        )
    potongan.append(f"--{boundary}--\r\n".encode("utf-8"))
    body = b"".join(potongan)
    return body, f"multipart/form-data; boundary={boundary}"


def panggil_graph(method, endpoint, token, data=None, headers=None,
                  params=None):
    """Satu panggilan ke Graph API dengan penanganan error yang jelas."""
    url = f"{GRAPH_BASE}{endpoint}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    hdrs = dict(headers or {})
    req = urllib.request.Request(url, data=data, method=method, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.status, json.load(resp)
    except urllib.error.HTTPError as e:
        try:
            badan = json.load(e)
            err = badan.get("error", {})
            pesan = (f"HTTP {e.code} — {err.get('message', badan)} "
                     f"(type: {err.get('type')}, code: {err.get('code')}, "
                     f"subcode: {err.get('error_subcode')})")
            if err.get("code") in (190, 102):
                pesan += (" Token tidak valid/kedaluwarsa — ambil Page access "
                          "token baru (lihat panduan-setup-api.md bagian B).")
            if err.get("code") == 200:
                pesan += (" Permission ditolak — kemungkinan permission "
                          "pages_manage_posts / pages_read_engagement belum "
                          "lolos app review Meta. Posting tetap manual dulu.")
        except Exception:  # noqa: BLE001 — badan bukan JSON
            pesan = f"HTTP {e.code}: {e.read()[:300]!r}"
        gagal(f"Graph API gagal: {pesan}")


def tentukan_jenis(teks, photo, video):
    """Tentukan endpoint + field berdasarkan jenis konten."""
    if video and photo:
        gagal("Pilih salah satu: --video ATAU --photo, tidak bisa dua-duanya "
              "dalam satu posting.")
    if video:
        return ("video", f"/videos", {"description": teks})
    if photo:
        return ("foto", f"/photos", {"caption": teks})
    return ("teks", f"/feed", {"message": teks})


def main():
    parser = argparse.ArgumentParser(
        description="Posting ke Facebook Page Akun Receh via Graph API. "
                    "Default: DRY-RUN (validasi saja, tanpa panggilan API).")
    parser.add_argument("--text",
                        help="teks posting (wajib, kecuali diambil dari item)")
    parser.add_argument("--item-id",
                        help="id item di konten-bank.json (opsional; kalau ada, "
                             "teks boleh diambil dari detail.draf/teks item)")
    parser.add_argument("--konten-bank", default=None,
                        help="path konten-bank.json (default: ../konten-bank.json "
                             "relatif dari file skrip ini)")
    parser.add_argument("--photo",
                        help="path file foto lokal (posting foto ke Page)")
    parser.add_argument("--video",
                        help="path file video lokal (posting video/Reels ke Page)")
    parser.add_argument("--live", action="store_true",
                        help="POSTING NYATA. Wajib disertai --approval-file.")
    parser.add_argument("--approval-file",
                        help="path file JSON persetujuan Seed "
                             "(item_id + tanggal + persetujuan). Wajib untuk --live.")
    args = parser.parse_args()

    page_id = os.environ.get("KANTOR_FB_PAGE_ID") or DEFAULT_PAGE_ID

    # ---- Item bank (opsional) ----
    item = None
    if args.item_id:
        konten_bank = args.konten_bank
        if not konten_bank:
            konten_bank = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "..", "konten-bank.json")
        _, items = muat_konten_bank(konten_bank)
        item = cari_item(items, args.item_id)
        if item is None:
            gagal(f"Item '{args.item_id}' tidak ditemukan di {konten_bank}.")
        if item.get("channel") not in ("facebook-akun-receh",):
            gagal(f"Item '{args.item_id}' channel-nya "
                  f"'{item.get('channel')}', bukan 'facebook-akun-receh'. "
                  "Skrip ini HANYA posting ke Page Akun Receh — jangan "
                  "pernah posting drama ke profil pribadi.")
        status = item.get("status")
        if status not in STATUS_BOLEH_POSTING:
            gagal(f"Item '{args.item_id}' berstatus '{status}'. Hanya status "
                  f"{STATUS_BOLEH_POSTING} yang boleh diposting.")

    # ---- Teks ----
    teks = args.text
    if not teks and item is not None:
        detail = item.get("detail") or {}
        for kunci in ("draf", "teks", "caption"):
            nilai = detail.get(kunci)
            if isinstance(nilai, str) and nilai.strip():
                teks = nilai.strip()
                break
    if not teks or not teks.strip():
        gagal("Teks posting kosong: isi --text, atau pilih item yang punya "
              "detail.draf/teks di konten-bank.json.")
    teks = teks.strip()

    # ---- Media ----
    foto_info = video_info = None
    if args.photo:
        foto_info = validasi_file(args.photo, "foto", MAX_FOTO_BYTES)
    if args.video:
        video_info = validasi_file(args.video, "video", MAX_VIDEO_BYTES)

    jenis, endpoint, fields = tentukan_jenis(teks, args.photo, args.video)

    # ---- Ringkasan request yang AKAN dikirim (dry-run maupun live) ----
    print("=" * 64)
    print("FACEBOOK PAGE POST — RINGKASAN REQUEST")
    print("=" * 64)
    print(f"Page          : Akun Receh (id {page_id})")
    print(f"Jenis         : {jenis}")
    print(f"Item bank     : {args.item_id or '(tidak pakai item bank)'}")
    print(f"Teks ({len(teks)} karakter):")
    print(f"  {teks[:300]}{'...' if len(teks) > 300 else ''}")
    if foto_info:
        print(f"Foto          : {foto_info[0]} ({foto_info[1]:,} byte, "
              f"{foto_info[2] or 'tipe tidak dikenal'})")
    if video_info:
        print(f"Video         : {video_info[0]} ({video_info[1]:,} byte, "
              f"{video_info[2] or 'tipe tidak dikenal'})")
    print(f"Endpoint      : POST {GRAPH_BASE}/{page_id}{endpoint}")
    print(f"Field         : {list(fields.keys())}"
          f"{' + file (multipart)' if (args.photo or args.video) else ''}")
    print("=" * 64)

    if not args.live:
        print("DRY-RUN: validasi lolos. TIDAK ada panggilan API, TIDAK ada "
              "posting. Tambahkan --live + --approval-file untuk posting nyata.")
        return 0

    # ---- Mode live: butuh persetujuan eksplisit ----
    if not args.approval_file:
        gagal("Mode --live WAJIB disertai --approval-file (JSON persetujuan "
              "Seed: item_id + tanggal + persetujuan). Posting DITOLAK.")
    item_id_persetujuan = args.item_id or "teks-bebas"
    persetujuan = baca_persetujuan(args.approval_file, item_id_persetujuan, teks)
    print(f"Persetujuan OK: {persetujuan['tanggal']} — "
          f"{persetujuan['persetujuan'][:120]}")

    token = os.environ.get("KANTOR_FB_PAGE_TOKEN")
    if not token:
        gagal("Environment KANTOR_FB_PAGE_TOKEN kosong — Page access token "
              "belum disiapkan. Lihat panduan-setup-api.md bagian B. "
              "Token TIDAK boleh ditulis di file repo mana pun.")
    params = {"access_token": token}
    if args.photo or args.video:
        file_field = "source"
        file_path = args.photo or args.video
        body, content_type = bangun_multipart(fields, file_field, file_path)
        status, hasil = panggil_graph(
            "POST", f"/{page_id}{endpoint}", token, data=body,
            headers={"Content-Type": content_type}, params=params)
    else:
        body = urllib.parse.urlencode(fields).encode("utf-8")
        status, hasil = panggil_graph(
            "POST", f"/{page_id}{endpoint}", token, data=body,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            params=params)
    post_id = hasil.get("id") or hasil.get("post_id")
    print(f"POSTING BERHASIL — post id: {post_id} (HTTP {status})")
    print(f"URL: https://www.facebook.com/{post_id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
