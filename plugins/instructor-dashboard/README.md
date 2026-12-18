# instructor-dashboard (강사 안내 대시보드 플러그인)

강사에게 보낼 일정·준비 사항·자료·링크·공지를 **하나의 주소**로 전달하는 대시보드를 대화로 만들고 업데이트합니다.

## 쓰는 법

1. 교육마다 폴더를 하나 만들고, Claude에서 새 대화를 시작하며 그 폴더를 선택합니다.
2. 대화창에 `/teacherboard` 를 입력합니다. (이 플러그인은 자동으로 시작하지 않고, 이 명령어나 "강사 대시보드 만들어줘" 같은 직접 요청에만 반응합니다.)
3. 나오는 안내에 따라 고객사 정보, 일정(시간표 또는 커리큘럼), 담당자, 로고·색상(없으면 모노톤)을 알려줍니다.
4. 아티팩트로 저장되면 Share 메뉴에서 **운영진은 편집자(Editor)**, **강사는 보기 전용(Viewer)** 으로 공유합니다.
5. 이후 일정·상태·메모·자료·공지·담당자·교육생 명단(엑셀)은 대시보드 화면에서 운영진이 직접 입력하면 강사 화면에 바로 반영됩니다.

## 로컬에서 시험하기

```
claude --plugin-dir ./marketplace/plugins/instructor-dashboard
```

샘플 데이터로 화면만 보고 싶다면:

```
python skills/dashboard/scripts/build.py skills/dashboard/examples/sample.json -o preview.html --standalone
```

## 파일 구성

```
.claude-plugin/plugin.json
commands/teacherboard.md     시작 명령어
commands/teacherboard-update.md   만든 대시보드를 최신 버전으로 올리는 명령어
CHANGELOG.md                 버전별 새 기능
skills/dashboard/
  SKILL.md                    Claude 가 따르는 작업 순서
  assets/template.html        대시보드 템플릿 (모든 기능 포함, 기본 모노톤)
  scripts/build.py            data.json → dashboard.html
  scripts/logo_color.py       로고에서 대표색·임베드 이미지 추출
  references/schema.md        data.json 항목 설명
  references/intake.md        시작할 때 보여 주는 정보 안내
  examples/sample.json
```
