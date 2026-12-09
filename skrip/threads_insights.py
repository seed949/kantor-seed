#!/usr/bin/env python3
"""Tarik insights Threads untuk Kantor Seed dan tulis ke statistik.json.

Fase 5 Kantor Seed — persiapan analitik otomatis (read-only).

Cara pakai (dari root repo kantor-seed):
    python3 skrip/threads_insights.py
    python3 skrip/threads_insights.py --start-date 2026-12-03 --end-date 2026-12-09
    python3 skrip/threads_insights.py --output statistik.json

Yang dilakukan skrip ini, sekali jalan:
  1. `threads-cli accounts` (1x) — cek akun yang terhubung.
  2. `threads-cli insights-overview` (1x per akun) — views/likes/replies/reposts
     periode yang diminta, zona waktu Asia/Jakarta.
  3. `threads-cli profile-threads --since/--until` (1x per akun) — hitung jumlah
     postingan akun itu dalam periode (maks. 50, halaman pertama saja).

Aturan yang dipatuhi:
  - READ-ONLY: tidak ada perintah tulis ke Threads (tanpa publish/hide/review).
  - TIDAK ada polling berulang: tiap perintah dipanggil SATU kali per akun.
  - Kena HTTP 429 / rate limit -> BERHENTI, catat errornya apa adanya di
    statistik.json, jangan ulangi perintahnya.
  - TIDAK ada token/kredensial di skrip ini — threads-cli memakai koneksi
    akun yang sudah terhubung lewat Meta Accounts Center.
  - Angka yang tidak tersedia ditulis null + catatan jujur, tidak dikarang.

Periode default: 7 hari terakhir sampai hari ini (WIB).
Output: statistik.json di root repo (atau sesuai --output), sesuai skema di
statistik-schema.md.
"""

import json
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

CLI = "/opt/hatch/bin/threads-cli"
TIMEZONE = "Asia/Jakarta"

# Akun Threads Seed (id dari `threads-cli accounts`, diverifikasi 9 Des 2026).
ACCOUNTS = {
    "threads-bujeel01": {"username": "bujeel01", "id": "17841469729262230"},
    "threads-masbud94": {"username": "masbud.94", "id": "17841453863772171"},
}

# Channel tanpa sumber API otomatis — dicatat manual (lihat statistik-schema.md).
MANUAL_CHANNELS = {
    "youtube-seedtv": {"catatan": "butuh OAuth Fase 4 — belum tersedia"},
    "pinterest": {"catatan": "belum ada sumber API — dicatat manual"},
    "tiktok-seed10270": {"catatan": "tidak ada API mudah — dicatat manual"},
    "adobe-stock": {
        "catatan": "dicek manual lewat browser — In review 23 per 9 Des 19:05 WIB"
    },
}


def run_cli(args):
    """Jalankan satu perintah threads-cli, kembalikan dict hasil JSON.

    Mengembalikan (data, error). Kalau perintah gagal (termasuk 429),
    data=None dan error berisi pesan error apa adanya — pemanggil TIDAK
    mengulang perintahnya.
    """
    cmd = [CLI] + args
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        return None, "timeout 120 detik saat memanggil: " + " ".join(cmd)
    except FileNotFoundError:
        return None, f"threads-cli tidak ditemukan di {CLI}"
    out = (proc.stdout or "").strip()
    err = (proc.stderr or "").strip()
    if proc.returncode != 0:
        return None, err or out or f"exit code {proc.returncode}"
    if not out:
        return None, "tidak ada output dari threads-cli"
    try:
        return json.loads(out), None
    except json.JSONDecodeError:
        return None, "output threads-cli bukan JSON: " + out[:200]


def get_nested(data, *keys, default=None):
    cur = data
    for key in keys:
        if not isinstance(cur, dict) or key not in cur:
            return default
        cur = cur[key]
    return cur


def fetch_account_stats(account_id, start, end):
    """Satu kali insights-overview + satu kali profile-threads untuk satu akun."""
    insights, err = run_cli([
        "insights-overview",
        "--account-id", account_id,
        "--start-date", start,
        "--end-date", end,
        "--sections", "all",
        "--time-zone-id", TIMEZONE,
    ])
    if insights is None:
        return None, f"insights-overview gagal: {err}"

    summary = get_nested(insights, "engagement_summary", default={}) or {}
    total = lambda name: get_nested(summary, name, "total")

    # Hitung postingan dalam periode (halaman pertama, maks. 50).
    posts_data, posts_err = run_cli([
        "profile-threads",
        "--account-id", account_id,
        "--first", "50",
        "--since", start,
        "--until", end,
    ])
    posts_periode = None
    posts_note = ""
    if posts_data is None:
        posts_note = f" jumlah postingan tidak terhitung ({posts_err})."
    else:
        rows = posts_data.get("posts") or posts_data.get("threads") or []
        posts_periode = len(rows)
        if posts_data.get("has_next_page"):
            posts_note = " jumlah postingan = halaman pertama saja (lebih dari 50)."

    followers = None
    net_followers = get_nested(summary, "net_followers", "value")

    stats = {
        "followers": followers,  # diisi dari `accounts` oleh pemanggil
        "posts_periode": posts_periode,
        "likes": total("likes"),
        "replies_diterima": total("replies"),
        "reposts": total("reposts"),
        "quotes": total("quotes"),
        "views": total("views"),
        "net_followers": net_followers,
        "catatan": "",
    }
    # Catatan jujur: tren persen diambil dari engagement_summary bila ada.
    pct = {}
    for name in ("views", "likes", "replies", "reposts"):
        v = get_nested(summary, name, "pct_change")
        if v is not None:
            pct[name] = v
    note_parts = [f"Periode {start} s.d. {end} (WIB), sumber insights-overview."]
    if pct:
        changes = ", ".join(f"{k} {v:+g}%" for k, v in pct.items())
        note_parts.append(f"Perubahan vs periode sebelumnya: {changes}.")
    if posts_note.strip():
        note_parts.append(posts_note.strip())
    if get_nested(insights, "follower_demographics") is None:
        note_parts.append("Demografi followers tidak tersedia dari Threads.")
    stats["catatan"] = " ".join(note_parts)
    return stats, None


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    start = end = None
    output = None
    i = 0
    while i < len(argv):
        if argv[i] == "--start-date" and i + 1 < len(argv):
            start, i = argv[i + 1], i + 2
        elif argv[i] == "--end-date" and i + 1 < len(argv):
            end, i = argv[i + 1], i + 2
        elif argv[i] == "--output" and i + 1 < len(argv):
            output, i = argv[i + 1], i + 2
        else:
            print(f"argumen tidak dikenal: {argv[i]}", file=sys.stderr)
            return 2

    # Hari ini menurut WIB (zona waktu Seed).
    try:
        from datetime import datetime
        today = datetime.now(ZoneInfo(TIMEZONE)).date()
    except Exception:
        today = date.today()
    end = end or today.isoformat()
    start = start or (today - timedelta(days=6)).isoformat()

    repo_root = Path(__file__).resolve().parent.parent
    out_path = Path(output) if output else repo_root / "statistik.json"

    # 1. Cek akun yang terhubung (1x).
    accounts_data, accounts_err = run_cli(["accounts"])
    followers_by_id = {}
    if accounts_data is not None:
        for acc in accounts_data.get("accounts", []):
            followers_by_id[str(acc.get("id"))] = acc.get("follower_count")
    else:
        print(f"PERINGATAN: `accounts` gagal ({accounts_err}); followers jadi null.",
              file=sys.stderr)

    channels = {}
    for key, acc in ACCOUNTS.items():
        stats, err = fetch_account_stats(acc["id"], start, end)
        if stats is None:
            # insights gagal total (mis. 429/binding): null + error sebenarnya.
            stats = {
                "followers": followers_by_id.get(acc["id"]),
                "posts_periode": None,
                "likes": None,
                "replies_diterima": None,
                "reposts": None,
                "quotes": None,
                "views": None,
                "net_followers": None,
                "catatan": (
                    f"Periode {start} s.d. {end} (WIB). "
                    f"Data TIDAK tersedia — {err}. "
                    "Perintah tidak diulang (aturan rate limit Threads)."
                ),
            }
            print(f"[{key}] GAGAL: {err}", file=sys.stderr)
        else:
            stats["followers"] = followers_by_id.get(acc["id"])
        channels[key] = stats

    channels.update(MANUAL_CHANNELS)

    result = {
        "meta": {
            "periode": f"{start} s.d. {end}",
            "diperbarui": today.isoformat(),
            "sumber": "threads-cli insights-overview",
        },
        "channels": channels,
    }
    out_path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n",
                        encoding="utf-8")

    # Ringkasan ke stdout.
    print(f"Periode: {start} s.d. {end} (WIB) — ditulis ke {out_path}")
    for key, acc in ACCOUNTS.items():
        s = channels[key]
        print(
            f"@{acc['username']}: followers={s['followers']}, "
            f"posts={s['posts_periode']}, views={s['views']}, "
            f"likes={s['likes']}, replies={s['replies_diterima']}, "
            f"reposts={s['reposts']}"
        )
    print("Channel manual (YouTube/Pinterest/TikTok/Adobe): lihat catatan di statistik.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
