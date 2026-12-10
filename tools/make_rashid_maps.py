"""Odtwarza wycinki mapy wokół miejsc Rashida (assets/maps/*.png) z aktualnej mapy tibiamaps.io.

Uruchamiaj tylko, gdy mapa w grze się zmieni:  python tools/make_rashid_maps.py
Dane: tibia-map-data (https://github.com/tibiamaps/tibia-map-data).
"""
import io
import sys
from pathlib import Path

import requests
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from today import RASHID, map_file  # noqa: E402

URL = "https://raw.githubusercontent.com/tibiamaps/tibia-map-data/main/data/floor-{z:02d}-map.png"
X0, Y0 = 31744, 30976      # lewy górny róg floor-07-map.png
TILES = 171                # wycinek 171×171 pól (Rashid na środkowym polu), w aplikacji pokazywany ×2

def load(z: int, cache: dict) -> Image.Image:
    if z not in cache:
        print(f"Pobieram mapę piętra {z}…")
        cache[z] = Image.open(io.BytesIO(requests.get(URL.format(z=z), timeout=120).content)).convert("RGB")
    return cache[z]


if __name__ == "__main__":
    floors: dict = {}
    for city, _place, (x, y, z) in RASHID.values():
        left, top = x - X0 - TILES // 2, y - Y0 - TILES // 2
        box = (left, top, left + TILES, top + TILES)
        img = load(z, floors).crop(box)
        if z < 7:
            # piętro wyżej: puste (czarne) pola wypełniamy przyciemnionym parterem, żeby było widać okolicę
            ground = ImageEnhance.Brightness(load(7, floors).crop(box)).enhance(0.45)
            mask = img.convert("L").point(lambda v: 255 if v > 0 else 0)
            img = Image.composite(img, ground, mask)
        out = map_file(city)
        out.parent.mkdir(parents=True, exist_ok=True)
        img.save(out, optimize=True)
        print(" ", out.relative_to(ROOT))
