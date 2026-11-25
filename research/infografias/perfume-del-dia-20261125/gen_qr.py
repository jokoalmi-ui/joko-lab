#!/usr/bin/env python3
"""Genera qr_fragrantica.png (300x300) para la ficha del dia."""
import urllib.parse
import urllib.request

URL = "https://www.fragrantica.com/perfume/Affinessence/Cuir-Curcuma-46383.html"
api = ("https://api.qrserver.com/v1/create-qr-code/?size=300x300&margin=8&data="
       + urllib.parse.quote(URL, safe=""))
req = urllib.request.Request(api, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=30) as r:
    data = r.read()
    print("http", r.status, "bytes", len(data), "type", r.headers.get("content-type"))
open("qr_fragrantica.png", "wb").write(data)

from PIL import Image  # noqa: E402
im = Image.open("qr_fragrantica.png")
print("PNG", im.size, im.mode)
