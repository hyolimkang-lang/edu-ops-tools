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

## 팀원 최초 설정 (처음 한 번만)

이 설정을 해 두면 이후 업데이트는 **직접 받을 필요가 없습니다.** 운영자가 새 버전을 올리면 Claude를 쓰는 중에 자동으로 적용됩니다(세션에서 첫 메시지를 보낸 뒤 최대 10분 안).

### 1. 컴퓨터에 필요한 것
- **Git** (Windows는 Git for Windows)
- **Python 3**
- **GitHub 계정** (운영자가 저장소에 초대하면 메일의 초대를 수락)
- **Claude 앱 또는 Claude Code**

### 2. GitHub 로그인을 컴퓨터에 저장
저장소가 비공개라서, 업데이트가 백그라운드에서 돌려면 이 컴퓨터에 GitHub 로그인이 **미리 저장**되어 있어야 합니다. 마켓플레이스를 처음 추가할 때 GitHub 로그인 창이 뜨면 로그인하고 승인하세요. 한 번 승인하면 저장됩니다. 로그인 창이 안 뜨면 터미널에서 `gh auth login` 후 `gh auth setup-git` 을 실행하는 방법도 있습니다.

### 3. 마켓플레이스 추가와 플러그인 설치
Claude Code(터미널에서 `claude`)에서 **한 줄씩 따로** 입력합니다.

```
/plugin marketplace add hyolimkang-lang/edu-ops-tools
```

```
/plugin install instructor-dashboard@edu-ops-tools
```

### 4. 자동 업데이트 켜기
설정 파일 `C:\Users\<내 사용자 이름>\.claude\settings.json` 에 아래 두 항목을 **합쳐 넣습니다.** 이미 같은 이름의 항목이 있으면 그 안에 없는 줄만 더하세요. 파일 편집이 어려우면 Claude에게 "이 설정을 settings.json에 병합해 줘"라고 요청해도 됩니다. 작업 전에 파일을 복사해 백업해 두세요.

```json
{
  "extraKnownMarketplaces": {
    "edu-ops-tools": {
      "source": { "source": "git", "url": "https://github.com/hyolimkang-lang/edu-ops-tools.git" },
      "autoUpdate": true
    }
  },
  "env": {
    "FORCE_AUTOUPDATE_PLUGINS": "1"
  }
}
```

- `autoUpdate` 는 이 마켓플레이스의 자동 업데이트를 켭니다. 직접 추가한 마켓플레이스는 기본값이 꺼져 있습니다.
- `FORCE_AUTOUPDATE_PLUGINS` 는 Claude 데스크톱 앱이 모든 자동 업데이트를 꺼 두기 때문에 필요합니다. 플러그인 업데이트만 다시 켭니다.

### 5. 잘 되는지 확인
1. Claude에서 **새 대화**를 열고 메시지를 한 번 보냅니다.
2. 최대 10분 정도 뒤에 `/plugin` 화면에서 설치된 버전이 최신인지 봅니다.
3. 새 버전이 적용되면 **새 대화**를 열면 반영됩니다. 열려 있던 대화에서는 `/reload-plugins` 를 실행해도 됩니다.

### 자동 업데이트가 안 될 때
- 저장소 초대를 수락했는지, GitHub 로그인이 저장되어 있는지(2번)를 먼저 확인하세요. 로그인이 없으면 업데이트가 **오류 표시 없이 조용히 실패**합니다.
- 급하면 `/plugin` 화면에서 직접 업데이트할 수 있습니다.
## 사용하는 법

1. 교육 하나당 폴더를 하나 만들고, Claude에서 새 대화를 시작하며 그 폴더를 선택합니다.
2. 대화창에 아래 명령어를 입력합니다. 이 플러그인은 **자동으로 시작하지 않습니다.** 이 명령어를 입력하거나 "강사 대시보드 만들어줘"라고 직접 요청할 때만 시작합니다.

```
/teacherboard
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
