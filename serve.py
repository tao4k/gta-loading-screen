#!/usr/bin/env python3
"""
GTA loading screen launcher.

Run:  python3 serve.py

What it does
  1. Pulls the latest files from GitHub (if this folder is a git clone).
  2. Serves the app at http://localhost:8000 and opens it in your browser.
  3. Tells the page which images are in the img/ folder, so any new image
     you add shows up on its own. No code edits and no numbering needed.
  4. Re-checks GitHub every few minutes while it runs.

Options
  --port 8000       port to serve on
  --interval 5      minutes between GitHub checks (0 = only check at launch)
  --no-pull         never talk to GitHub
  --no-open         do not open the browser automatically

Stop it with Ctrl+C. Needs only Python 3, nothing else to install.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(ROOT, "img")
IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp")


def natural_key(name):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", name)]


def list_images():
    try:
        names = [
            n for n in os.listdir(IMG_DIR)
            if n.lower().endswith(IMAGE_EXTS) and not n.startswith(".")
        ]
    except FileNotFoundError:
        names = []
    names.sort(key=natural_key)
    return ["img/" + n for n in names]


def git_pull():
    """Returns (changed, message). Never raises."""
    if not os.path.isdir(os.path.join(ROOT, ".git")):
        return False, "not a git clone, skipping GitHub check"
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        r = subprocess.run(
            ["git", "pull", "--ff-only"],
            cwd=ROOT, capture_output=True, text=True, timeout=60, env=env,
        )
    except FileNotFoundError:
        return False, "git is not installed, skipping GitHub check"
    except subprocess.TimeoutExpired:
        return False, "GitHub check timed out, using local files"
    lines = (r.stdout + r.stderr).strip().splitlines()
    last = lines[-1] if lines else ""
    if r.returncode != 0:
        return False, "couldn't pull from GitHub (" + (last or "unknown error") + "), using local files"
    if "up to date" in (r.stdout + r.stderr).lower():
        return False, "already up to date"
    return True, "pulled new files from GitHub"


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Accept-Ranges", "bytes")
        super().end_headers()

    def log_message(self, fmt, *args):
        pass  # keep the terminal quiet

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/images.json":
            body = json.dumps(list_images()).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        rng = self.headers.get("Range")
        if rng:
            fs = self.translate_path(self.path)
            if os.path.isfile(fs) and self.send_range(fs, rng):
                return
        super().do_GET()

    # Safari needs byte-range support to play audio, which Python's built-in
    # server does not do by itself.
    def send_range(self, fs, rng):
        size = os.path.getsize(fs)
        m = re.match(r"bytes=(\d*)-(\d*)$", rng.strip())
        if not m or (m.group(1) == "" and m.group(2) == ""):
            return False
        if m.group(1) == "":
            start = max(0, size - int(m.group(2)))
            end = size - 1
        else:
            start = int(m.group(1))
            end = int(m.group(2)) if m.group(2) else size - 1
        end = min(end, size - 1)
        if start >= size or start > end:
            self.send_response(416)
            self.send_header("Content-Range", f"bytes */{size}")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return True
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(fs))
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        try:
            with open(fs, "rb") as f:
                f.seek(start)
                remaining = end - start + 1
                while remaining > 0:
                    chunk = f.read(min(65536, remaining))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remaining -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass
        return True


def pull_loop(minutes, stop):
    while not stop.wait(minutes * 60):
        changed, msg = git_pull()
        if changed:
            print(f"[{msg}] now showing {len(list_images())} images")


def main():
    ap = argparse.ArgumentParser(description="GTA loading screen launcher")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--interval", type=float, default=5, help="minutes between GitHub checks, 0 = launch only")
    ap.add_argument("--no-pull", action="store_true")
    ap.add_argument("--no-open", action="store_true")
    args = ap.parse_args()

    if not args.no_pull:
        _, msg = git_pull()
        print("GitHub:", msg)

    server = None
    port = args.port
    for p in range(args.port, args.port + 10):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", p), Handler)
            port = p
            break
        except OSError:
            continue
    if server is None:
        sys.exit(f"Could not find a free port starting at {args.port}.")

    url = f"http://localhost:{port}"
    print(f"{len(list_images())} images found in img/")
    print(f"Running at {url}   (press Ctrl+C to stop)")

    stop = threading.Event()
    if not args.no_pull and args.interval > 0:
        threading.Thread(target=pull_loop, args=(args.interval, stop), daemon=True).start()
    if not args.no_open:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        stop.set()
        server.server_close()


if __name__ == "__main__":
    main()
