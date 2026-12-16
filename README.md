# edu-ops-tools (교육 운영 플러그인 마켓플레이스)

교육 운영 업무를 돕는 Claude Code 플러그인 모음입니다.

| 플러그인 | 설명 |
|---|---|
| `instructor-dashboard` | 강사에게 전달할 일정·준비 사항·자료·링크·공지를 한 개의 주소로 보여주는 대시보드를 대화로 만들고 업데이트 |

## 설치하는 법

Claude Code에서 아래 두 줄을 **한 줄씩 따로** 입력합니다. 각 줄을 입력하고 Enter를 누른 뒤 끝날 때까지 기다리세요.

```
/plugin marketplace add hyolimkang-lang/edu-ops-tools
```

```
/plugin install instructor-dashboard@edu-ops-tools
```

**필요한 것**: Claude Code, Git, Python 3 (대시보드 파일을 만드는 스크립트가 사용), 아티팩트 기능이 켜진 Claude 계정
저장소가 비공개이면 GitHub 계정이 저장소에 초대되어 있어야 하고, 마켓플레이스 추가 때 개인 액세스 토큰이 필요할 수 있습니다.

## 사용하는 법

1. 교육 하나당 폴더를 하나 만들고, Claude에서 새 대화를 시작하며 그 폴더를 선택합니다.
2. 대화창에 아래 명령어를 입력합니다. 이 플러그인은 **자동으로 시작하지 않습니다.** 이 명령어를 입력하거나 "강사 대시보드 만들어줘"라고 직접 요청할 때만 시작합니다.

```
/new-dashboard
```

3. 나오는 안내를 보고 정보를 알려주면 대시보드가 만들어져 Claude 계정에 비공개 아티팩트로 저장됩니다.
4. 아티팩트의 Share 메뉴에서 운영진은 편집자(Editor), 강사는 보기 전용(Viewer)으로 공유합니다.

## 업데이트 받는 법

운영자가 저장소를 수정해 올리면, 팀원은 아래로 최신 버전을 받습니다.

```
/plugin marketplace update edu-ops-tools
```

## 운영자(배포하는 사람)를 위한 안내

1. 이 폴더가 저장소의 맨 위 폴더입니다. 맨 위에 `.claude-plugin/marketplace.json` 이 있어야 합니다.
2. 플러그인을 고쳤다면 `plugins/instructor-dashboard/.claude-plugin/plugin.json` 의 `version` 을 **반드시 올려** 주세요. 버전은 이 한 곳에서만 관리합니다(`marketplace.json` 에는 적지 않음). 숫자가 같으면 새 내용을 올려도 팀원에게 배포되지 않습니다.
3. 저장소가 비공개라면 팀원 계정에 해당 저장소 접근 권한이 있어야 합니다.
4. 올리기 전에 내 컴퓨터에서 먼저 시험하려면:

```
/plugin marketplace add ./marketplace
/plugin install instructor-dashboard@edu-ops-tools
```
