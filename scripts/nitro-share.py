#!/usr/bin/env python3
"""Upload files or text to 015 and print a share link.

Uses only the Python standard library. Example:
  scripts/nitro-share.py --expires 60 --downloads 1 ./report.pdf
  scripts/nitro-share.py --text "hello" --expires 1440
"""
import argparse
import hashlib
import http.cookiejar
import json
import mimetypes
import secrets
import sys
import urllib.error
import urllib.request

DEFAULT_BASE = "https://nitro.taild1c05c.ts.net:8472"


class Client:
    def __init__(self, base: str):
        self.base = base.rstrip("/") + "/api"
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def _open(self, req):
        try:
            with self.opener.open(req, timeout=60) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as exc:
            body = exc.read().decode(errors="replace")
            raise SystemExit(f"request failed ({exc.code}): {body}")

    def json(self, method: str, path: str, body: dict):
        data = json.dumps(body).encode()
        req = urllib.request.Request(
            self.base + path,
            data=data,
            method=method,
            headers={"Content-Type": "application/json"},
        )
        return self._open(req)

    def upload_slice(self, file_id: str, index: int, chunk: bytes, filename: str):
        boundary = "----nitro-share-" + secrets.token_hex(12)
        parts = []
        for name, value in (("id", file_id), ("index", str(index))):
            parts.append(
                f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n".encode()
            )
        safe_name = filename.replace('"', "_").replace("\r", "").replace("\n", "")
        parts.append(
            (
                f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{safe_name}\"\r\n"
                "Content-Type: application/octet-stream\r\n\r\n"
            ).encode()
            + chunk
            + b"\r\n"
        )
        parts.append(f"--{boundary}--\r\n".encode())
        req = urllib.request.Request(
            self.base + "/file/slice",
            data=b"".join(parts),
            method="POST",
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        )
        return self._open(req)


def upload_file(client: Client, path: str) -> dict:
    with open(path, "rb") as fh:
        data = fh.read()
    filename = path.rsplit("/", 1)[-1]
    mime = mimetypes.guess_type(filename)[0] or "application/octet-stream"
    created = client.json(
        "POST",
        "/file/create",
        {"size": len(data), "mime_type": mime, "hash": hashlib.sha1(data).hexdigest()},
    )
    info = created["data"]
    file_id = info["id"]
    chunk_size = int(info.get("chunk_size") or 262144)
    if info.get("type") != "upload":
        uploaded = set(info.get("chunks") or [])
        total = max(1, (len(data) + chunk_size - 1) // chunk_size)
        for index in range(1, total + 1):
            if index in uploaded:
                continue
            chunk = data[(index - 1) * chunk_size : index * chunk_size]
            client.upload_slice(file_id, index, chunk, filename)
        client.json("POST", "/file/finish", {"id": file_id})
    return {"id": file_id, "file_name": filename}


def main() -> int:
    parser = argparse.ArgumentParser(description="Share files or text via 015")
    parser.add_argument("files", nargs="*", help="files to upload")
    parser.add_argument("--base", default=DEFAULT_BASE, help=f"site URL (default {DEFAULT_BASE})")
    parser.add_argument("--text", help="share text instead of files")
    parser.add_argument("--expires", type=int, default=1440, help="expiry in minutes (default 1440, max 43200)")
    parser.add_argument("--downloads", type=int, default=1, help="max downloads/views (default 1)")
    parser.add_argument("--password", help="require a password")
    parser.add_argument("--pickup", action="store_true", help="generate a pickup code")
    args = parser.parse_args()

    if args.text is not None and args.files:
        parser.error("use either --text or files, not both")
    if args.text is None and not args.files:
        parser.error("provide at least one file or --text")
    if not 1 <= args.expires <= 43200:
        parser.error("--expires must be between 1 and 43200 minutes")

    client = Client(args.base)
    if args.text is not None:
        share_type = "text"
        payload = {"type": "text", "text": args.text}
    else:
        share_type = "file"
        payload = {"type": "file", "files": [upload_file(client, p) for p in args.files]}

    config = {
        "expire_time": args.expires,
        "download_nums": args.downloads,
        "has_password": bool(args.password),
        "password": args.password or "",
        "has_pickup_code": bool(args.pickup),
        "has_notify": False,
        "locale": "en",
    }
    payload["config"] = config
    result = client.json("POST", "/share", payload)["data"]
    share_url = f"{args.base.rstrip('/')}/s/{result['id']}"
    print(share_url)
    if result.get("pickup_code"):
        print(f"pickup code: {result['pickup_code']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
