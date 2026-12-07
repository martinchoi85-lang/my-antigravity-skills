---
name: rules-audit
description: 전역·프로젝트 규칙(GEMINI.md, AGENTS.md, .agents/rules)과 모든 스킬의 description을 한꺼번에 점검해 중복, 충돌, 모호한 규칙, 서로 헷갈리는 스킬 설명을 찾고 정리안을 제안한다. 규칙이나 스킬을 추가·수정한 뒤, 또는 "규칙 점검", "스킬 정리", "rules audit" 요청에 사용한다. 실수 하나를 규칙으로 만드는 일에는 사용하지 않는다(mistake-to-rule 사용).
---

# rules-audit

승인 전에는 어떤 파일도 수정하지 않는다.

## 1. 수집 (존재하는 것만)
- 전역 규칙: `~/.gemini/GEMINI.md`, `~/.gemini/AGENTS.md`, `~/.gemini/config/GEMINI.md`, `~/.gemini/config/AGENTS.md`, `~/.gemini/config/rules/*.md`
- 전역 스킬: `~/.gemini/config/skills/*/SKILL.md`, 레거시 `~/.gemini/antigravity/skills/*/SKILL.md`
- 프로젝트: `GEMINI.md`, `AGENTS.md`, `.agents/rules/*.md`, `.agents/skills/*/SKILL.md` (레거시 `.agent/` 포함)
- 사용자가 Gemini 앱의 요청사항이나 Skill 문구를 붙여넣었으면 함께 점검한다.
- `mistake-to-rule` 스킬의 `references/ledger.md`가 있으면 읽고, 각 규칙이 어떤 실수에서 나왔는지 참고한다.

## 2. 점검 항목
1. 중복: 같은 내용이 여러 곳에 있는가. 어느 한 곳에만 남길지 제안한다.
2. 충돌: 동시에 지킬 수 없는 규칙이 있는가.
3. 모호함: 지켰는지 확인할 수 없는 규칙, 측정할 수 없는 숫자.
4. 범위 오류: 한 프로젝트에만 해당하는 규칙이 전역에 있거나, 그 반대인 경우.
5. 죽은 규칙: 존재하지 않는 경로·도구·스크립트를 가리키는 규칙.
6. 스킬 설명 겹침: 대표 요청 문장 5~10개를 만들어 각 문장에 어떤 스킬이 걸릴지 판단한다. 두 개 이상 걸리거나 하나도 안 걸리면 문제다.
7. 제외 조건 누락: 비슷한 스킬이 있는데 description에 "~에는 사용하지 않는다(대신 X 사용)"가 없는 경우.
8. 길이: SKILL.md 본문 500줄 이상, description 1,024자 이상, 전역 GEMINI.md가 불필요하게 긴 경우.
9. 이름과 폴더명이 다른 스킬, 같은 이름이 전역과 레거시 경로에 중복된 스킬.

## 3. 보고
```
## 규칙·스킬 점검 결과
| 우선순위 | 위치 | 문제 | 제안 |
|---|---|---|---|

## 스킬 트리거 시뮬레이션
| 요청 문장 | 걸리는 스킬 | 판정 |
|---|---|---|
```
그다음 파일별로 수정 diff를 제안하고, 승인받은 항목만 반영한다. 삭제를 제안할 때는 그 규칙이 장부의 어떤 실수에서 나왔는지 확인하고 함께 밝힌다.
