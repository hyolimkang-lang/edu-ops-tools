# instructor-dashboard (강사 안내 대시보드 플러그인)

강사에게 보낼 일정·준비 사항·자료·링크·공지를 **하나의 주소**로 전달하는 대시보드를 대화로 만들고 업데이트합니다.

## 쓰는 법

1. 플러그인을 설치한 뒤 Claude 에게 "강사 대시보드 만들어줘"라고 말합니다.
2. Claude 가 고객사 정보, 일정(시간표 또는 커리큘럼), 담당자, 로고·색상(없으면 모노톤)을 물어봅니다.
3. 아티팩트로 발행되면 Share 메뉴에서 **운영진은 편집자(Editor)**, **강사는 보기 전용(Viewer)** 으로 공유합니다.
4. 이후 일정·상태·메모·자료·공지·담당자·교육생 명단(엑셀)은 대시보드 화면에서 운영진이 직접 입력하면 강사 화면에 바로 반영됩니다.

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
skills/dashboard/
  SKILL.md                 Claude 가 따르는 작업 순서
  assets/template.html     대시보드 템플릿 (모든 기능 포함, 기본 모노톤)
  scripts/build.py         data.json → dashboard.html
  scripts/logo_color.py    로고에서 대표색·임베드 이미지 추출
  references/schema.md
  examples/sample.json
```
