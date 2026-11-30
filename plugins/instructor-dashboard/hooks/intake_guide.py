#!/usr/bin/env python3
"""세션이 시작될 때 실행되어, 첫 대화에서 보여줄 '시작 안내'를 Claude 에게 전달합니다.

- 작업 폴더에 data.json 이 이미 있으면(= 대시보드를 만들던 폴더) 아무것도 하지 않습니다.
- 환경변수 INSTRUCTOR_DASHBOARD_GUIDE=off 로 끌 수 있습니다.
"""
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
GUIDE = ROOT / "skills" / "dashboard" / "references" / "intake.md"


def main():
    if os.environ.get("INSTRUCTOR_DASHBOARD_GUIDE", "").lower() == "off":
        return
    if (pathlib.Path(os.getcwd()) / "data.json").exists():
        return
    try:
        guide = GUIDE.read_text(encoding="utf-8")
    except OSError:
        return
    ctx = (
        "[강사 대시보드 플러그인] 이 세션에서 사용자가 보내는 첫 메시지에는 내용이 무엇이든(인사말 포함) "
        "답변 맨 앞에 아래 '시작 안내'를 그대로 보여 주세요. 이후 사용자가 알려 주는 정보로 "
        "instructor-dashboard 스킬의 '새로 만들기' 절차를 진행하세요. "
        "사용자가 다른 구체적인 작업(예: 코드 수정)을 분명히 요청했다면 안내는 한 줄로 줄이고 그 요청을 우선하세요. "
        "안내를 한 번 보여 준 뒤에는 반복하지 마세요.\n\n--- 시작 안내 ---\n" + guide
    )
    # ensure_ascii=True(기본값): 콘솔 인코딩과 상관없이 안전하게 전달됩니다.
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": ctx}}))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # 안내 실패가 세션 시작을 막으면 안 됩니다.
        sys.exit(0)
