#!/usr/bin/env python3
"""로고 이미지에서 대표 색상과 임베드용 data URI 를 뽑습니다.

사용법:
  python logo_color.py logo.png            # {"color": "#rrggbb", "data_uri": "data:image/png;base64,..."} 출력
Pillow 가 없으면 색상은 뽑지 못하고(color: null), 파일이 작을 때만 data URI 를 만듭니다.
이 경우 색상은 사용자에게 HEX 로 직접 물어보세요. 색이 없으면 모노톤이 기본입니다.
"""
import base64
import colorsys
import io
import json
import mimetypes
import pathlib
import sys


def dominant_color(img):
    img = img.convert("RGBA")
    img.thumbnail((96, 96))
    buckets = {}
    for r, g, b, a in img.getdata():
        if a < 200:
            continue
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if s < 0.25 or v < 0.2 or v > 0.97:  # 흰색·회색·검정 계열 제외
            continue
        key = (round(h * 24), round(s * 4), round(v * 4))
        buckets[key] = buckets.get(key, 0) + 1 + s  # 선명한 색에 가중
    if not buckets:
        return None
    h, s, v = max(buckets, key=buckets.get)
    r, g, b = colorsys.hsv_to_rgb(h / 24, min(s / 4 + 0.1, 1), min(max(v / 4, 0.45), 0.85))
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    path = pathlib.Path(sys.argv[1])
    raw = path.read_bytes()
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    out = {"color": None, "data_uri": None}
    try:
        from PIL import Image  # type: ignore

        img = Image.open(io.BytesIO(raw))
        out["color"] = dominant_color(img)
        img.thumbnail((480, 160))  # 헤더에 들어갈 크기로 줄임
        buf = io.BytesIO()
        img.convert("RGBA").save(buf, "PNG", optimize=True)
        raw, mime = buf.getvalue(), "image/png"
    except ImportError:
        print("Pillow 가 없어 대표색을 뽑지 못했습니다. 색상은 HEX 로 직접 받으세요.", file=sys.stderr)
    if len(raw) <= 200 * 1024:
        out["data_uri"] = f"data:{mime};base64," + base64.b64encode(raw).decode()
    else:
        print("로고 파일이 200KB 를 넘어 임베드하지 않았습니다. 더 작은 이미지를 받아 주세요.", file=sys.stderr)
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
