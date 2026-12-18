#!/usr/bin/env python3
"""발행된 강사 대시보드(HTML)에서 data.json 을 복원합니다.

대시보드 안의 `const DATA = {...};` 부분을 찾아 JSON 으로 꺼냅니다.
표준 라이브러리만 사용합니다.

사용법:
  python extract_data.py <대시보드 HTML 또는 읽기 결과가 저장된 파일> -o data.json

- 입력 파일에 설명 문장이 섞여 있어도(도구가 돌려준 결과 그대로여도) 됩니다.
- 'updated'(마지막 업데이트 시각)는 새로 빌드할 때 다시 채워지도록 뺍니다.
"""
import argparse
import json
import pathlib
import re
import sys


def extract(text):
    m = re.search(r"const\s+DATA\s*=\s*(?:/\*DATA_START\*/)?\s*", text)
    if not m:
        raise SystemExit("오류: 'const DATA =' 를 찾지 못했습니다. 강사 대시보드가 아니거나, 내용이 잘려 있을 수 있습니다.")
    try:
        data, _ = json.JSONDecoder().raw_decode(text, m.end())
    except ValueError as e:
        raise SystemExit(f"오류: DATA 를 JSON 으로 읽지 못했습니다 ({e}). 이 플러그인 이전 방식으로 만든 대시보드이면 data.json 을 직접 복원해야 합니다.")
    if not isinstance(data, dict) or "days" not in data:
        raise SystemExit("오류: 읽은 DATA 에 교육 날짜(days)가 없습니다. 다른 파일이 아닌지 확인해 주세요.")
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", help="대시보드 HTML(또는 읽기 결과 파일)")
    ap.add_argument("-o", "--out", default="data.json")
    args = ap.parse_args()
    text = pathlib.Path(args.src).read_text(encoding="utf-8", errors="replace")
    data = extract(text)
    old_ver = data.get("pluginVersion", "")
    data.pop("updated", None)
    pathlib.Path(args.out).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"복원했습니다: {args.out}")
    print(f"- 과정: {data.get('course', '')} / 고객사: {(data.get('brand') or {}).get('name', '')}")
    print(f"- 만든 플러그인 버전: {old_ver or '(기록 없음: 구버전)'}")
    print(f"- 차수 {len(data.get('sessions') or [])}개, 교육일 {len(data.get('days') or [])}일, 공지 {len(data.get('notes') or [])}건")


if __name__ == "__main__":
    main()