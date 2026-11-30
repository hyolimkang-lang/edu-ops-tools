# edu-ops-tools (교육 운영 플러그인 마켓플레이스)

교육 운영 업무를 돕는 Claude Code 플러그인 모음입니다.

| 플러그인 | 설명 |
|---|---|
| `instructor-dashboard` | 강사에게 전달할 일정·준비 사항·자료·링크·공지를 한 개의 주소로 보여주는 대시보드를 대화로 만들고 업데이트 |

## 팀원이 설치하는 법

Claude Code(터미널에서 `claude` 실행)에서 아래 두 줄을 차례로 입력합니다.

```
/plugin marketplace add <조직또는사용자>/<저장소이름>
/plugin install instructor-dashboard@edu-ops-tools
```

설치가 끝나면 새 대화를 시작하고 아무 말이나 입력하세요. 필요한 정보 안내가 먼저 나옵니다.

**필요한 것**: Claude Code, Python 3 (대시보드 파일을 만드는 스크립트가 사용), 아티팩트 기능이 켜진 Claude 계정

## 업데이트 받는 법

운영자가 저장소를 수정해 올리면, 팀원은 아래로 최신 버전을 받습니다.

```
/plugin marketplace update edu-ops-tools
```

## 운영자(배포하는 사람)를 위한 안내

1. 이 폴더(`marketplace/`)를 통째로 Git 저장소로 올립니다. 폴더 맨 위에 `.claude-plugin/marketplace.json` 이 있어야 합니다.
2. 플러그인을 고쳤다면 `plugins/instructor-dashboard/.claude-plugin/plugin.json` 과 `.claude-plugin/marketplace.json` 의 `version` 을 함께 올려 주세요. 버전이 같으면 팀원에게 업데이트가 안 보일 수 있습니다.
3. 저장소가 비공개라면 팀원 계정에 해당 저장소 접근 권한이 있어야 합니다.
4. 올리기 전에 내 컴퓨터에서 먼저 시험하려면:

```
/plugin marketplace add ./marketplace
/plugin install instructor-dashboard@edu-ops-tools
```

## 시작 안내를 끄고 싶을 때

팀원이 시작 안내를 보고 싶지 않다면 환경변수 `INSTRUCTOR_DASHBOARD_GUIDE=off` 를 설정하세요. 작업 폴더에 `data.json` 이 이미 있으면(= 대시보드를 만들던 폴더) 안내는 자동으로 나오지 않습니다.
