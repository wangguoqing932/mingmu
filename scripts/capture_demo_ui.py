# -*- coding: utf-8 -*-
"""Capture the English report page for the worked-example figure (file stem figure6_worked_example).

Serves app/demo_en.py headlessly, renders it in a Chromium-based browser at CAPTURE_SCALE and
writes outputs/figures/_ui_shot.png: the report element only, no page gutter, no browser chrome.
scripts/figures_v2.py::fig6 reads that file. The page is PAGE_PX CSS px wide and prints
172.5 mm wide in the figure.

Run from the project root (Playwright with Edge, Chrome or bundled Chromium):
    python scripts/capture_demo_ui.py                           # capture only
    python scripts/capture_demo_ui.py --render                  # capture, then redraw the figure
    python scripts/capture_demo_ui.py --render --out .tmp/fig2  # redraft into a scratch directory
"""
from __future__ import annotations

import argparse
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "app" / "demo_en.py"
OUT_PNG = ROOT / "outputs" / "figures" / "_ui_shot.png"
PAGE_PX = 1400              # keep in step with app/demo_en.py
CAPTURE_SCALE = 4           # 1400 CSS px x 4 = 5600 px for 172.5 mm, above the 600 dpi export


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def serve(port: int) -> subprocess.Popen:
    env = dict(os.environ, PYTHONUTF8="1")
    return subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", str(PAGE),
         "--server.headless", "true", "--server.address", "127.0.0.1",
         "--server.port", str(port), "--browser.gatherUsageStats", "false"],
        cwd=str(ROOT), env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def wait_until_ready(port: int, proc: subprocess.Popen, timeout: float = 90.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if proc.poll() is not None:
            raise SystemExit(f"streamlit exited with code {proc.returncode} before serving")
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/_stcore/health", timeout=2) as r:
                if r.read() == b"ok":
                    return
        except Exception:
            time.sleep(0.5)
    raise SystemExit("streamlit did not become ready in time")


def launch_browser(p):
    for channel in ("msedge", "chrome", None):
        try:
            return p.chromium.launch(channel=channel, headless=True), channel
        except Exception:
            continue
    raise SystemExit("no Chromium-based browser available to Playwright (Edge, Chrome, chromium)")


def capture(url: str) -> dict:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser, channel = launch_browser(p)
        page = browser.new_page(viewport={"width": PAGE_PX, "height": 1200},
                                device_scale_factor=CAPTURE_SCALE)
        page.goto(url, wait_until="networkidle", timeout=60_000)
        page.wait_for_selector("#report", timeout=60_000)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(700)
        box = page.locator("#report").bounding_box()
        page.locator("#report").screenshot(path=str(OUT_PNG))
        browser.close()
    return {"width": box["width"], "height": box["height"],
            "browser": channel or "chromium"}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--url", help="capture an instance that is already serving")
    ap.add_argument("--render", action="store_true",
                    help="redraw outputs/figures/figure6_worked_example afterwards")
    ap.add_argument("--out", default="outputs/figures",
                    help="directory for --render (use a scratch one while iterating)")
    args = ap.parse_args()

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    if args.url:
        info = capture(args.url)
    else:
        port = free_port()
        proc = serve(port)
        try:
            wait_until_ready(port, proc)
            info = capture(f"http://127.0.0.1:{port}")
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
    print(f"[capture] {OUT_PNG} ({info['width']} x {info['height']} CSS px "
          f"x {CAPTURE_SCALE}, {info['browser']})")
    if args.render:
        sys.path.insert(0, str(ROOT / "scripts"))
        os.chdir(ROOT)
        import figures_v2
        figures_v2.fig6(args.out)


if __name__ == "__main__":
    main()
