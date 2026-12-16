#!/usr/bin/env python3
"""로고 이미지를 대시보드용으로 가공합니다: 배경 제거 + 여백 정리 + 대표색 추출 + 임베드용 data URI.

사용법:
  python -I logo_color.py <로고파일> [--out 결과.png]

출력(JSON 한 줄):
  {"color": "#rrggbb" 또는 null, "data_uri": "data:image/...", "bg_removed": true/false,
   "transparent_ratio": 0.0~1.0, "note": "처리 결과 설명", "preview": "결과.png 경로(있을 때)"}

- 배경 제거는 항상 시도합니다. 이미 투명한 PNG/SVG 는 그대로 쓰고, 단색(흰색 등) 배경은 가장자리부터
  채워 가며 투명하게 만듭니다. 사진처럼 복잡한 배경은 제거하지 못하고 bg_removed=false 로 알립니다.
  이 경우 호출한 쪽(Claude)이 사용자에게 알리고 투명 PNG/SVG 를 다시 찾아야 합니다.
- Pillow 가 필요합니다. 없으면 `python -m pip install pillow` 로 설치하세요(사용자에게 먼저 알리세요).
"""
import base64
import colorsys
import io
import json
import mimetypes
import pathlib
import sys
import warnings
from collections import deque

warnings.filterwarnings("ignore")

MAX_BYTES = 200 * 1024


def out(obj):
    # ensure_ascii=True: 콘솔 인코딩(cp949 등)과 상관없이 안전하게 읽히도록 한글을 \uXXXX 로 내보냄
    print(json.dumps(obj))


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


def already_transparent(img):
    a = img.getchannel("A")
    hist = a.histogram()
    total = sum(hist)
    return total and (sum(hist[:250]) / total) > 0.03  # 3% 이상 투명하면 이미 투명 로고로 본다


def dist(c1, c2):
    return max(abs(c1[0] - c2[0]), abs(c1[1] - c2[1]), abs(c1[2] - c2[2]))


def remove_solid_background(img, tol=40):
    """가장자리 색을 배경으로 보고, 가장자리와 이어진 같은 색 영역만 투명하게 만든다. 성공하면 (img, True)."""
    w, h = img.size
    px = img.load()
    border = [px[x, 0] for x in range(w)] + [px[x, h - 1] for x in range(w)] + \
             [px[0, y] for y in range(h)] + [px[w - 1, y] for y in range(h)]
    n = len(border)
    bg = tuple(sorted(c[i] for c in border)[n // 2] for i in range(3))  # 중앙값
    # 가장자리 대부분이 같은 색이어야 단색 배경으로 판단
    close = sum(1 for c in border if dist(c, bg) <= tol)
    if close / n < 0.85:
        return img, False
    seen = bytearray(w * h)
    q = deque()
    for x in range(w):
        q.append((x, 0)); q.append((x, h - 1))
    for y in range(h):
        q.append((0, y)); q.append((w - 1, y))
    while q:
        x, y = q.popleft()
        if x < 0 or y < 0 or x >= w or y >= h or seen[y * w + x]:
            continue
        c = px[x, y]
        if dist(c, bg) > tol:
            continue
        seen[y * w + x] = 1
        q.append((x + 1, y)); q.append((x - 1, y)); q.append((x, y + 1)); q.append((x, y - 1))
    # 투명 처리 + 가장자리 번짐 완화(투명 영역과 맞닿은 옅은 픽셀을 반투명으로)
    for y in range(h):
        for x in range(w):
            if seen[y * w + x]:
                px[x, y] = (0, 0, 0, 0)
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if seen[y * w + x]:
                continue
            if seen[y * w + x + 1] or seen[y * w + x - 1] or seen[(y + 1) * w + x] or seen[(y - 1) * w + x]:
                r, g, b, a = px[x, y]
                d = dist((r, g, b), bg)
                if d < tol * 2:
                    px[x, y] = (r, g, b, int(a * min(1.0, d / (tol * 2))))
    return img, True


def trim(img, pad=4):
    box = img.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    if not box:
        return img
    l, t, r, b = box
    l, t = max(0, l - pad), max(0, t - pad)
    r, b = min(img.width, r + pad), min(img.height, b + pad)
    return img.crop((l, t, r, b))


def main():
    args = [a for a in sys.argv[1:]]
    if not args:
        raise SystemExit(__doc__)
    dest = None
    if "--out" in args:
        i = args.index("--out")
        dest = pathlib.Path(args[i + 1])
        del args[i:i + 2]
    path = pathlib.Path(args[0])
    raw = path.read_bytes()
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    res = {"color": None, "data_uri": None, "bg_removed": False, "transparent_ratio": 0.0, "note": ""}

    # SVG 는 원래 투명 배경이므로 그대로 임베드 (Pillow 로 열 수 없음)
    if path.suffix.lower() == ".svg" or raw.lstrip()[:5].lower() in (b"<?xml", b"<svg "):
        if len(raw) <= MAX_BYTES:
            res.update(bg_removed=True, note="SVG 로고: 투명 배경이라 그대로 사용",
                       data_uri="data:image/svg+xml;base64," + base64.b64encode(raw).decode())
        else:
            res["note"] = "SVG 가 200KB 를 넘어 임베드하지 않았습니다."
        out(res)
        return

    try:
        from PIL import Image  # type: ignore
    except ImportError:
        res["note"] = "Pillow 가 없어 배경 제거를 할 수 없습니다. `python -m pip install pillow` 후 다시 실행하세요."
        out(res)
        raise SystemExit(2)

    img = Image.open(io.BytesIO(raw)).convert("RGBA")
    img.thumbnail((800, 400))  # 처리 속도와 용량을 위해 줄임
    if already_transparent(img):
        res["bg_removed"] = True
        res["note"] = "이미 투명 배경인 로고입니다."
    else:
        img, ok = remove_solid_background(img)
        res["bg_removed"] = ok
        res["note"] = "단색 배경을 제거했습니다." if ok else \
            "배경이 단색이 아니라서 제거하지 못했습니다. 투명 PNG 또는 SVG 로고를 다시 찾아야 합니다."
    img = trim(img)
    img.thumbnail((480, 160))
    a = img.getchannel("A")
    hist = a.histogram()
    total = sum(hist)
    res["transparent_ratio"] = round(sum(hist[:10]) / total, 3) if total else 0.0
    if res["bg_removed"] and not (0.02 <= res["transparent_ratio"] <= 0.97):
        # 배경이 거의 안 지워졌거나, 로고까지 지워진 경우
        if res["transparent_ratio"] > 0.97:
            res["bg_removed"] = False
            res["note"] = "배경 제거 결과가 비정상입니다(로고까지 지워짐). 다른 로고 파일이 필요합니다."
    res["color"] = dominant_color(img)
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    data = buf.getvalue()
    if dest:
        dest.write_bytes(data)
        res["preview"] = str(dest)
    if len(data) <= MAX_BYTES:
        res["data_uri"] = "data:image/png;base64," + base64.b64encode(data).decode()
    else:
        res["note"] += " (결과가 200KB 를 넘어 임베드하지 않았습니다. 더 작은 이미지가 필요합니다.)"
    out(res)


if __name__ == "__main__":
    main()
