# Ensemble Me 문서 작성 계획

> For agentic workers use superpowers:executing-plans.

**Goal** README에서 세 가지 제작 질문에 답하는 한국어 문서로 연결한다.
**Architecture** 문서마다 한 가지 질문과 그림을 두고 상세 기준은 원본에 연결한다.
**Tech Stack** Markdown, HTML, SVG
**Spec** [승인한 B안](../specs/2026-12-21-ensemble-guides-design.md)

## 작업과 검증

- [x] `docs/workflow.md`에 기존 그림을 넣고 여섯 역할과 Effort를 전역 배정표에 대조한다.
- [x] `docs/models-and-skills.md`에 역할별 예와 스킬 표를 작성하고 로컬 SKILL.md 목록과 비교한다.
- [x] `docs/visual-direction.md`의 장면 예시와 검수 시점을 style 문서 세 편에 대조한다.
- [x] 뒤의 두 문서와 이름이 같은 HTML과 SVG를 만들고 self_check.py와 verify_geometry.py로 검사한다.
- [x] README.md에 상대 링크를 추가하고 이미지, 링크, git diff --check 결과를 확인한다.
