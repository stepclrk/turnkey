"""Shared helpers for the browser tests.

The game keeps its state inside a closure. These tests build a copy of index.html with a
small test hook (window.__T) injected at the /*HOOK*/ marker, and open that copy in Chrome.
Set CHROME to a Chrome/Chromium binary if Playwright has no browser of its own installed.
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TMP = Path(__file__).resolve().parent / ".tmp"

HOOK = (
    "window.__T={get L(){return L},P,DEV,get state(){return state},get screen(){return screen},"
    "get idx(){return idx},get lives(){return lives},get stars(){return save.stars},"
    "get ghosts(){return ghosts},steer,play,setSparks(n){sparksGot=n;},"
    "calm(){ghosts=[];L.spikes.clear();}};"
)


def build(fast=False):
    """Write the hooked copy and return its file:// URL. fast=True speeds the key up for bot runs."""
    src = (ROOT / "index.html").read_text()
    assert src.count("/*HOOK*/") == 1, "index.html has lost its /*HOOK*/ marker"
    out = src.replace("/*HOOK*/", HOOK)
    if fast:
        assert "const PSPEED=6.2," in out, "PSPEED constant has moved"
        out = out.replace("const PSPEED=6.2,", "const PSPEED=45,")
    TMP.mkdir(exist_ok=True)
    f = TMP / ("fast.html" if fast else "game.html")
    f.write_text(out)
    return f.as_uri()


async def launch(p):
    exe = os.environ.get("CHROME")
    args = ["--no-sandbox", "--autoplay-policy=no-user-gesture-required"]
    if exe:
        return await p.chromium.launch(executable_path=exe, args=args)
    return await p.chromium.launch(args=args)
