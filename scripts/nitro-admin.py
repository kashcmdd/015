#!/usr/bin/env python3
"""Recovery/admin CLI for 015 Redis metadata and upload files.

Run on the nitro host (needs Docker access, usually via sudo):
  sudo python3 scripts/nitro-admin.py list
  sudo python3 scripts/nitro-admin.py revoke <share_id>
"""
import argparse
import datetime
import json
import os
import shlex
import subprocess
import sys
import time

REDIS_CMD = os.environ.get("NITRO_REDIS_CMD", "docker exec 015-redis redis-cli --raw")
UPLOADS = os.environ.get("NITRO_UPLOADS", "/srv/appdata/015/uploads")
SHARE_PREFIX = "015:shareInfoMap:"
FILE_MAP = "015:fileInfoMap"
REL_MAP = "015:fileShareRelational"
PICKUP_PREFIX = "015:pickupCode:"


def redis(*args: str) -> str:
    proc = subprocess.run(
        [*shlex.split(REDIS_CMD), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return proc.stdout


def redis_scan(pattern: str) -> list[str]:
    keys = redis("--scan", "--pattern", pattern).splitlines()
    return sorted(k for k in keys if k)


def load_json(raw: str):
    raw = raw.strip()
    if not raw:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return None


def load_file_map() -> dict:
    out = redis("HGETALL", FILE_MAP).splitlines()
    files = {}
    for i in range(0, len(out) - 1, 2):
        files[out[i]] = load_json(out[i + 1]) or {}
    return files


def upload_bytes_on_disk() -> int:
    total = 0
    try:
        for entry in os.scandir(UPLOADS):
            if entry.is_file():
                total += entry.stat().st_size
    except FileNotFoundError:
        pass
    return total


def human_bytes(n: int) -> str:
    value = float(n)
    for unit in ("B", "KiB", "MiB", "GiB"):
        if value < 1024 or unit == "GiB":
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024
    return f"{n} B"


def cmd_list(args) -> int:
    files = load_file_map()
    now = int(time.time())
    keys = redis_scan(SHARE_PREFIX + "*")
    shares = []
    for key in keys:
        share_id = key[len(SHARE_PREFIX):]
        data = load_json(redis("GET", key)) or {}
        expire_at = int(data.get("expire_time") or 0)
        remaining = int(data.get("download_nums") or 0)
        active = expire_at > now and remaining > 0
        if not args.all and not active:
            continue
        file_entries = data.get("files") or []
        size = sum(int(files.get(f.get("id", ""), {}).get("size") or 0) for f in file_entries)
        names = ", ".join(str(f.get("file_name") or f.get("id") or "?") for f in file_entries)
        share_type = data.get("type") or "?"
        if share_type == "text":
            preview = " ".join(str(data.get("text") or "").split())
            label = f"text: {preview[:40]}{'...' if len(preview) > 40 else ''}"
        else:
            label = names[:70]
        exp = datetime.datetime.fromtimestamp(expire_at).strftime("%Y-%m-%d %H:%M") if expire_at else "-"
        shares.append((share_id, share_type, label, size, exp, remaining, "pw" if data.get("password") else "-", active))
    shares.sort(key=lambda s: (not s[7], s[4]))
    print(f"{'SHARE ID':<24} {'TYPE':<4} {'ACTIVE':<6} {'EXPIRES':<16} {'LEFT':>4} {'SIZE':>9}  {'PW':<2} CONTENT")
    for row in shares:
        print(f"{row[0]:<24} {row[1]:<4} {'yes' if row[7] else 'no':<6} {row[4]:<16} {row[5]:>4} {human_bytes(row[3]):>9}  {row[6]:<2} {row[2]}")
    total_files = sum(int(v.get("size") or 0) for v in files.values())
    disk = upload_bytes_on_disk()
    active_ids = {row[0] for row in shares if row[7]}
    active_file_ids = set()
    for key in redis_scan(SHARE_PREFIX + "*"):
        share_id = key[len(SHARE_PREFIX):]
        if share_id not in active_ids:
            continue
        data = load_json(redis("GET", key)) or {}
        for f in data.get("files") or []:
            active_file_ids.add(f.get("id"))
    reclaimable = sum(
        int(files.get(fid, {}).get("size") or 0)
        for fid in files
        if fid not in active_file_ids
    )
    print()
    print(f"active shares: {len(active_ids)} | total shares in Redis: {len(keys)}")
    print(f"uploads dir: {human_bytes(disk)} on disk | file metadata total: {human_bytes(total_files)}")
    print(f"orphaned/expired file bytes (not referenced by active shares): {human_bytes(reclaimable)}")
    return 0


def cmd_revoke(args) -> int:
    share_id = args.share_id
    key = SHARE_PREFIX + share_id
    raw = redis("GET", key).strip()
    if not raw:
        print(f"share not found: {share_id}", file=sys.stderr)
        return 1
    data = load_json(raw) or {}
    removed_files = 0
    kept_files = 0
    for entry in data.get("files") or []:
        file_id = entry.get("id")
        if not file_id:
            continue
        rel_raw = redis("HGET", REL_MAP, file_id).strip()
        rel = load_json(rel_raw) or []
        rel = [sid for sid in rel if sid != share_id]
        if rel:
            redis("HSET", REL_MAP, file_id, json.dumps(rel))
            kept_files += 1
        else:
            redis("HDEL", REL_MAP, file_id)
            redis("HDEL", FILE_MAP, file_id)
            for name in (file_id, file_id + "_tmp"):
                path = os.path.join(UPLOADS, name)
                if os.path.isdir(path):
                    for entry2 in os.scandir(path):
                        if entry2.is_file():
                            os.unlink(entry2.path)
                    os.rmdir(path)
                elif os.path.exists(path):
                    os.unlink(path)
            removed_files += 1
    redis("DEL", key)
    pickup = data.get("pickup_code")
    if pickup:
        redis("DEL", PICKUP_PREFIX + str(pickup))
    kind = data.get("type", "?")
    print(f"revoked {kind} share {share_id}; removed {removed_files} file(s), kept {kept_files} shared file(s)")
    return 0


def main() -> int:
    global UPLOADS
    parser = argparse.ArgumentParser(description="015 admin/recovery CLI")
    parser.add_argument("--uploads", default=None, help=f"uploads path (default {UPLOADS})")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_list = sub.add_parser("list", help="list active shares and disk usage")
    p_list.add_argument("--all", action="store_true", help="include expired/exhausted shares still in Redis")
    p_list.set_defaults(func=cmd_list)
    p_revoke = sub.add_parser("revoke", help="revoke a share and delete unshared files")
    p_revoke.add_argument("share_id")
    p_revoke.set_defaults(func=cmd_revoke)
    args = parser.parse_args()
    if args.uploads:
        UPLOADS = args.uploads
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
