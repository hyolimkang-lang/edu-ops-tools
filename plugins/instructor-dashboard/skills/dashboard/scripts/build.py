#!/usr/bin/env python3
"""강사 대시보드 빌드 스크립트.

data.json 을 읽어 assets/template.html 의 DATA 자리에 넣고 dashboard.html 을 만듭니다.
표준 라이브러리만 사용합니다.

사용법:
  python build.py data.json -o dashboard.html            # 아티팩트 발행용 (html/head/body 래퍼 제거)
  python build.py data.json -o preview.html --standalone # 브라우저에서 바로 열어 보는 완전한 HTML
"""
import argparse
import datetime
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_TEMPLATE = HERE.parent / "assets" / "template.html"
MONO = "#2b2b36"  # 브랜드색이 없을 때 쓰는 모노톤 기본색
TEAM_KEYS = {"name", "org", "role", "mail"}  # 개인정보 보호: 전화번호 등은 걸러냄
WARN = []


def warn(msg):
    WARN.append(msg)
    print("경고:", msg, file=sys.stderr)


def norm_time(s):
    """'9:00-10:30', '09:00~10:30' 등을 '09:00 – 10:30' 로 통일"""
    m = re.match(r"^\s*(\d{1,2}):(\d{2})\s*[-–~]\s*(\d{1,2}):(\d{2})\s*$", s or "")
    if not m:
        return s
    a, b, c, d = m.groups()
    return f"{int(a):02d}:{b} – {int(c):02d}:{d}"


def plugin_version():
    """이 스크립트가 들어 있는 플러그인의 버전(plugin.json)을 읽습니다. 대시보드 왼쪽 아래에 운영진에게만 표시됩니다."""
    try:
        p = HERE.parents[2] / ".claude-plugin" / "plugin.json"
        return str(json.loads(p.read_text(encoding="utf-8")).get("version", ""))
    except Exception:
        return ""


def weekday_ko(iso):
    d = datetime.date.fromisoformat(iso)
    return "월화수목금토일"[d.weekday()]


def prepare(data):
    d = dict(data)
    brand = dict(d.get("brand") or {})
    brand.setdefault("name", "")
    brand["color"] = brand.get("color") or MONO
    brand.setdefault("initial", (brand["name"] or "C")[:1])
    brand.setdefault("logo", None)
    d["brand"] = brand

    ins = dict(d.get("instructor") or {})
    if not ins.get("name"):
        warn("instructor.name 이 비어 있습니다.")
        ins["name"] = "강사"
    ins.setdefault("title", "")
    d["instructor"] = ins

    d["scheduleMode"] = d.get("scheduleMode") or "timetable"
    if d["scheduleMode"] not in ("timetable", "curriculum"):
        warn("scheduleMode 는 timetable 또는 curriculum 이어야 합니다. timetable 로 대체합니다.")
        d["scheduleMode"] = "timetable"

    days = d.get("days") or []
    if not days:
        raise SystemExit("오류: days (교육 날짜)가 최소 1개 필요합니다.")
    for i, day in enumerate(days):
        if not day.get("iso"):
            raise SystemExit(f"오류: days[{i}].iso (YYYY-MM-DD)가 필요합니다.")
        day.setdefault("tab", f"Day {i + 1}")
        day.setdefault("date", f"{day['iso'][5:7]}.{day['iso'][8:10]} ({weekday_ko(day['iso'])})")
        day["slots"] = day.get("slots") or []
        for s in day["slots"]:
            s["t"] = norm_time(s.get("t", ""))
        if d["scheduleMode"] == "timetable" and not day["slots"]:
            raise SystemExit(f"오류: 시간표형인데 days[{i}].slots 가 비어 있습니다.")
    d["days"] = days

    d["modules"] = d.get("modules") or {}
    if d["scheduleMode"] == "curriculum":
        for day in days:
            if not d["modules"].get(day["iso"]):
                warn(f"{day['iso']} 의 modules 가 비어 있습니다.")

    if not d.get("course"):
        warn("course (과정명)가 비어 있습니다.")
        d["course"] = "교육과정"
    if not d.get("courseSub"):
        a, b = days[0]["iso"], days[-1]["iso"]
        d["courseSub"] = a.replace("-", ".") if a == b else f"{a.replace('-', '.')} – {b[5:].replace('-', '.')}"

    if not d.get("kpis"):
        d["kpis"] = [
            {"icon": "📅", "label": "교육일까지", "value": "", "unit": days[0]["iso"].replace("-", ".")},
            {"icon": "📍", "label": "장소 · 방식", "value": d.get("venue", "-"), "unit": d.get("venueDetail", "")},
            {"icon": "👥", "label": "수강 인원", "value": str(d.get("headcount", "-")), "unit": "명" if d.get("headcount") else ""},
        ]
    if len(d["kpis"]) != 3:
        warn("kpis 는 3개를 권장합니다.")
    d["kpis"][0]["value"] = ""  # D-day 는 화면에서 오늘 날짜 기준으로 자동 계산

    now = datetime.datetime.now().strftime("%Y.%m.%d %H:%M")
    d["updated"] = d.get("updated") or f"{now} 업데이트"

    team = []
    for p in d.get("team") or []:
        q = {k: v for k, v in p.items() if k in TEAM_KEYS}
        if set(p) - TEAM_KEYS:
            warn(f"담당자 '{p.get('name')}'의 허용되지 않는 항목({', '.join(sorted(set(p) - TEAM_KEYS))})은 제외했습니다.")
        if q.get("mail") and "@" not in q["mail"]:
            warn(f"담당자 '{p.get('name')}'의 mail 이 이메일 형식이 아닙니다.")
        team.append(q)
    d["team"] = team

    d["events"] = d.get("events") or []
    for e in d["events"]:
        if e.get("type") not in ("meet", "task", "etc"):
            e["type"] = "etc"

    tasks = d.get("tasks") or []
    seen = set()
    for i, t in enumerate(tasks, 1):
        t.setdefault("id", f"t{i}")
        if t["id"] in seen:
            raise SystemExit(f"오류: tasks 의 id '{t['id']}' 가 중복됩니다.")
        seen.add(t["id"])
        t.setdefault("sub", "")
        t.setdefault("st", "todo")
        if t["st"] not in ("ok", "wip", "todo", "hold"):
            warn(f"tasks '{t['n']}' 의 st 값이 올바르지 않아 todo 로 바꿉니다.")
            t["st"] = "todo"
        if not t.get("due"):
            raise SystemExit(f"오류: tasks '{t.get('n')}' 에 due (YYYY-MM-DD)가 필요합니다.")
    d["tasks"] = tasks

    for key, prefix in (("files", "f"), ("links", "l"), ("notes", "n")):
        items = d.get(key) or []
        for i, it in enumerate(items, 1):
            it.setdefault("id", f"{prefix}{i}")
            if key != "notes":
                it.setdefault("kind", "link")
                u = it.get("url", "")
                if it["kind"] == "link" and not u.startswith("https://"):
                    warn(f"{key} '{it.get('n')}' 의 url 은 https:// 로 시작해야 합니다.")
                    it["url"] = ""
        d[key] = items

    sessions = d.get("sessions") or []
    ids = set()
    for i, s in enumerate(sessions, 1):
        s.setdefault("id", f"s{i}")
        s.setdefault("name", f"{i}차수")
        s.setdefault("dates", "")
        if s["id"] in ids:
            raise SystemExit(f"오류: sessions 의 id '{s['id']}' 가 중복됩니다.")
        ids.add(s["id"])
    d["sessions"] = sessions
    for key in ("files", "links"):
        for it in d[key]:
            if it.get("session") and it["session"] not in ids:
                warn(f"{key} '{it.get('n')}' 의 session '{it['session']}' 이(가) sessions 에 없어 '과정 공통'으로 둡니다.")
                it.pop("session")

    d["shareUrl"] = d.get("shareUrl", "")
    d["pluginVersion"] = plugin_version() or d.get("pluginVersion", "")
    return d


def to_artifact(html):
    html = re.sub(r"(?s)^\s*<!doctype html>\s*<html[^>]*>\s*<head>\s*", "", html, flags=re.I)
    html = re.sub(r'<meta charset="utf-8">\s*', "", html, flags=re.I)
    html = re.sub(r'<meta name="viewport"[^>]*>\s*', "", html, flags=re.I)
    html = re.sub(r'<meta name="robots"[^>]*>\s*', "", html, flags=re.I)
    html = re.sub(r"</head>\s*<body>\s*", "\n", html, flags=re.I)
    html = re.sub(r"\s*</body>\s*</html>\s*$", "\n", html, flags=re.I)
    m = re.search(r"<title>.*?</title>\s*", html, flags=re.S)
    if m:  # 제목은 파일 맨 앞(첫 8KB 안)에 있어야 함
        html = m.group(0) + html.replace(m.group(0), "", 1)
    return html


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", help="강의 데이터 JSON")
    ap.add_argument("-o", "--out", default="dashboard.html")
    ap.add_argument("--template", default=str(DEFAULT_TEMPLATE))
    ap.add_argument("--standalone", action="store_true", help="아티팩트용 래퍼 제거를 하지 않음")
    args = ap.parse_args()

    data = json.loads(pathlib.Path(args.data).read_text(encoding="utf-8"))
    data = prepare(data)
    tpl = pathlib.Path(args.template).read_text(encoding="utf-8")
    if "/*DATA_START*/" not in tpl or "/*DATA_END*/" not in tpl:
        raise SystemExit("오류: 템플릿에 DATA 표시(/*DATA_START*/ … /*DATA_END*/)가 없습니다.")

    js = json.dumps(data, ensure_ascii=False, indent=1)
    js = js.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    html = re.sub(r"/\*DATA_START\*/.*?/\*DATA_END\*/", lambda m: js, tpl, count=1, flags=re.S)

    title = data.get("title") or (f"{data['brand']['name']} 강사 대시보드" if data["brand"]["name"] else "강사 대시보드")
    html = re.sub(r"<title>.*?</title>", lambda m: f"<title>{title}</title>", html, count=1, flags=re.S)

    if not args.standalone:
        html = to_artifact(html)
    pathlib.Path(args.out).write_text(html, encoding="utf-8")
    print(f"만들었습니다: {args.out} ({len(html) // 1024}KB, 경고 {len(WARN)}건)")


if __name__ == "__main__":
    main()
