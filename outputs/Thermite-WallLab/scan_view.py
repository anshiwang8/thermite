"""Create an offline HTML view of spatial contrasts measured at successive positions."""
import argparse
from base64 import b64encode
import hashlib
from html import escape
from pathlib import Path
import struct
import zipfile
import zlib
import numpy as np
from scene import spatial_contrast


def png(a):
    def chunk(key, payload):
        return (struct.pack(">I", len(payload)) + key + payload +
                struct.pack(">I", zlib.crc32(key + payload)))
    limit = np.percentile(abs(a), 99)
    t = np.clip(a.T / max(limit, 1e-6), -1, 1)[:, :, None]
    zero = np.array([15, 37, 48])
    plus, minus = np.array([255, 192, 116]), np.array([80, 227, 210])
    colors = zero + np.maximum(t, 0)*(plus-zero) - np.minimum(t, 0)*(minus-zero)
    pixels = b"".join(b"\x00" + row.tobytes() for row in colors.astype("uint8"))
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", *a.shape, 8, 2, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))
    return b64encode(data).decode(), limit


def panels(path):
    if path.suffix.lower() == ".csv":
        a = np.loadtxt(path, delimiter=",", skiprows=1, ndmin=2)
        if len(a) < 11 or a.shape[1] < 4 or not np.isfinite(a).all():
            raise ValueError("Expected output from walllab.py scan")
        yield path.name, a[:, 1:], "Scan index, left to right", "FFT bins 2–" + str(a.shape[1]), "dB"
        return
    if hashlib.md5(path.read_bytes()).hexdigest() != "2973aa728046c8f53e982e20bec0ca4a":
        raise ValueError("Expected Pulsed radar.zip, Zenodo 10962520")
    with zipfile.ZipFile(path) as z:
        for p in sorted(n for n in z.namelist() if n.endswith(".rd3") and n.startswith("Pulsed radar/")):
            raw = np.frombuffer(z.read(p), dtype="<i2").astype(float).reshape(-1, 368)
            a = spatial_contrast(raw)[:, :150]
            yield p.split("/")[1], a, f"0 to {(len(raw)-1)*.002884:.2f} m along specimen", \
                "Samples 0–149 of 368", "ADC counts"


def render(path, dest):
    measured = path.suffix.lower() != ".csv"
    note = ("""These are real 2.3 GHz scans of steel reinforcement <b>within concrete</b>. Curved bands
    remain when the antenna moves past fixed metal. The samples represent echo delay, with early
    returns at the top. The long horizontal features also show imperfect background removal.
    These data establish neither room-scale range nor Thermite performance.
    <a href="https://zenodo.org/records/10962520">M. Solla, Universidade de Vigo (2024)</a> supplied
    the pulsed radar measurements. We subtracted the median across positions and cropped the display."""
    if measured else """Each column is one fixed stop. The top row is the lowest retained beat bin.
    Each color shows the difference from that row’s median across stops. Repeat in reverse order.
    A patch that follows the same physical position could be a reflector, a stud or a coupling change.
    This plot does not identify the object or which side it is on.""")
    html = """<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Thermite | Spatial contrast</title><style>
    body{margin:auto;max-width:1060px;padding:4vw;font:16px/1.5 system-ui;color:#16353b;background:#f3f6f3}
    h1{font-size:clamp(30px,4vw,48px);letter-spacing:-.04em;margin:.3em 0}
    h2{font-size:21px;margin:0}small,a{color:#00675f}small{letter-spacing:.12em;font-weight:700}
    p{max-width:850px}figure{margin:28px 0;background:white;padding:18px;border:1px solid #cfddd7;break-inside:avoid}
    img{display:block;width:100%;height:clamp(120px,16vw,205px);margin:13px 0}figcaption,header{display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;align-items:center}
    figcaption,span{font:14px/1.4 system-ui;color:#46616a}</style>
    <small>THERMITE &nbsp; / &nbsp; WALL LAB</small><h1>""" + (
        "What stays visible as the sensor moves" if measured else "Spatial contrast across the scan"
    ) + "</h1><p>" + note + "</p><p>Turquoise marks negative differences and amber marks positive ones. Each panel clips at its own 99th percentile of absolute contrast.</p>"
    for name, a, horizontal, vertical, unit in panels(path):
        url, lim = png(a)
        html += f"""<figure><header><h2>{escape(name)}</h2><span>{len(a):,} positions &nbsp; · &nbsp;
        ±{lim:.2f} {unit}</span></header>
        <img src="data:image/png;base64,{url}" alt="Signed residual heatmap, {escape(name)}">
        <figcaption><span>{horizontal}</span><span>{vertical} ↓</span></figcaption></figure>"""
    Path(dest).write_text(html + "</html>", encoding="utf8")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    cli.add_argument("html")
    args = cli.parse_args()
    render(args.data, args.html)
