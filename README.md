![Ensemble Me — 더블베이스, 드럼, 기타, 피아노가 함께 연주하는 재즈 음반 표지](docs/ensemble-me.png)

# Ensemble Me

고정 카메라 한 대로 찍은 재즈 합주를 한 편의 긴 연주 영상으로 편집하는 작업 공간입니다. **Orca에서 전역 스킬 `/ensemble-flow`와 함께 사용합니다.** 완성하면 원음과 화면을 맞춘 `master.mp4`와 YouTube 설명란에 붙여 넣을 `chapters.txt`가 남습니다.

기타가 짧은 프레이즈를 끝내고 드럼이 응답하는 순간을 떠올려 보세요. 두 연주자의 눈빛이 맞았다면 전체 화면을 조금 더 유지할 수 있습니다. 주고받는 리듬이 또렷하다면 같은 시점의 두 화면을 나란히 보여 줄 수도 있습니다. 어떤 구도를 택해도 연주와 쉼은 그대로 이어집니다.

## 새 합주 영상 편집하기

1. Orca에서 이 프로젝트를 열고 `input/`에 촬영 순서대로 `01.MP4`, `02.MP4`처럼 번호를 붙인 원본을 넣습니다. 확장자는 대소문자를 구분하지 않습니다.
2. `references/`에 제작 프롬프트에서 지정한 영상을 넣습니다. 촬영분마다 달라지는 연주자 이름, 크레딧, 원하는 연출은 프롬프트에 적습니다.
3. 프로젝트 루트의 Codex 세션에서 아래처럼 기존 제작 프롬프트를 그대로 붙여 넣습니다. 한 번의 제작 작업을 **Run**이라고 부릅니다.

```text
/ensemble-flow

[기존 영상 제작 프롬프트 전문]
```

이어서 작업할 때는 기존 Run ID를 알려 주세요. 같은 작업 공간과 편집본에서 재개합니다. 원본, 레퍼런스 영상, 작업 기록과 완성본은 로컬에 보관합니다. YouTube에 자동으로 게시하지 않습니다.

## 누가 어떤 스킬을 쓰나요?

`ensemble-flow`가 제작 순서와 세션별 책임을 정하고, Orca가 작업을 배정하고 결과를 전달합니다. 이 저장소는 각 세션이 공유하는 분석 도구와 편집 환경을 제공합니다.

![C가 제작 요청을 정리하고 선택적으로 H가 분류합니다. A의 분석을 바탕으로 B와 C가 각각 연출을 제안합니다. C가 편집하면 D와 E가 독립적으로 검토하고 C가 최종본을 확정합니다.](docs/workflow.svg)

점선은 대량 분류를 요청했을 때만 거치는 단계입니다. [도식 크게 보기](docs/workflow.svg) · [도식 원본](docs/workflow.html)

아래 표는 [AGENTS.md](AGENTS.md)의 역할별 선택 기준입니다. 각 세션은 맡은 판단에 필요한 스킬만 엽니다. 실제로 읽고 쓸 수 있는 파일은 Orca가 전달한 작업 지시서로 정합니다.

| 단계와 담당 세션 | 판단할 내용 | 필요할 때 여는 스킬과 도구 |
| --- | --- | --- |
| 준비 · C / Codex | 원본, 크레딧, 레퍼런스와 출력 조건을 정리하고 Run을 관리합니다. | 전역 `ensemble-flow`, `orca-cli`, `orchestration` |
| 사전 분류 · H / Antigravity | 연주, 대화, 조율의 경계를 표시하고 애매한 구간은 A에게 넘깁니다. | `ffmpeg-skill`, `watch` |
| 분석 · A / Antigravity | 곡과 솔로의 경계, 악기 간 응답, 시선과 가림을 기록합니다. 레퍼런스에서는 색감과 컷 길이를 살핍니다. | `watch`, `beat-sync-editing`, `music-to-video`의 분석기, `taste-distillation`, 한국어 대화에는 MLX Whisper |
| 연출 · B / Claude | 어떤 반응을 언제 보여 줄지 제안하고, 통합안에서 놓친 장면을 한 번 더 짚습니다. | `video-editing`, `beat-sync-editing` |
| 연출 · C / Codex | B의 제안을 읽기 전에 구도와 전환 시점을 정리합니다. 두 안을 비교해 편집 방향을 정합니다. | `beat-sync-editing`, `remotion-markup` |
| 편집 · C / Codex | 컷과 원음을 맞추고 가상 카메라, 악기명, 자막을 필요한 구간에 넣습니다. | `ffmpeg-skill`, `remotion-best-practices`, `remotion-markup`, `remotion-captions` |
| 감상 검토 · D / Claude | 긴 화면의 여운, 유머와 효과의 반복이 감상에 어떤 영향을 주는지 봅니다. | `video-editing` |
| 편집 검토 · E / Codex | 프레이즈 끝과 화면 전환, 손과 악기의 가림, 챕터 시작 시각을 확인합니다. | `beat-sync-editing`, `ffmpeg-skill` |
| 마무리 · C / Codex | 두 리뷰를 반영하고 최종 편집본에서 곡별 시작 시각을 뽑습니다. | `yt-chapters` |

<details>
<summary>특정 장면에서만 쓰는 스킬 6개</summary>

- `ffmpeg`는 미디어 전처리에, `video-edit`은 간단한 자르기와 변환에 씁니다. `ffmpeg-skill`로 충분하면 한 가지만 엽니다.
- `yt-edit`은 대화로 확인한 구간 안에서만 편집 후보를 찾습니다. 말이 없는 동안에도 솔로와 반주가 이어질 수 있습니다.
- `object-separation`은 연주자 뒤로 글자가 지나가는 장면처럼 마스크가 필요할 때 검토합니다.
- `media-use`는 허용된 로컬 소재 작업에, `openchatcut`은 사용자가 해당 편집기 작업을 요청했을 때 씁니다. 필요한 추가 엔진이나 앱은 별도로 준비합니다.

</details>

## 파일로 따라가는 편집 과정

한 Run의 기준 경로는 `work/ensemble-flow/<run-id>/`입니다. 편집으로 시각이 바뀌어도 **cueId**를 따라가면 원본에서 같은 장면을 찾을 수 있습니다.

| 파일 | 누가 만들고 어떻게 쓰나요? |
| --- | --- |
| `run.json`, `brief.md` | C가 Orca의 Run 정보와 이번 합주의 제작 조건을 저장합니다. |
| `packets/`, `dispatch/` | C가 후속 요청과 작업별 실행 기록을 보관합니다. 재개 시 어떤 요청이 완료됐는지 확인합니다. |
| `ingest.tsv` | 사전 분류를 요청한 경우 H가 작성합니다. A가 이 기록을 참고해 연주 구간을 확정합니다. |
| `analysis/index.md`, `analysis/S001.tsv` | A가 곡마다 솔로와 응답이 담긴 원본 파일과 시각, 추천 구도와 그 근거를 기록합니다. B와 C는 같은 기록을 독립적으로 읽습니다. |
| `analysis/references.md` | A가 레퍼런스에서 발견한 기법과 적용 가능한 장면을 기록합니다. C는 다음 Run에서 재사용할 항목을 `work/ensemble-flow/_refs/references.md`에 병합합니다. |
| `direction/opus.md`, `direction/astra.md` | 각각 B와 C의 연출안입니다. C는 통합한 결정을 `edit.tsv`에 적고 B의 `objections.md`를 검토한 뒤 렌더링합니다. |
| `cut/v01/` | C가 `candidate.mp4`, `timeline.tsv`, `chapters.txt`, 장면별 `frames/`와 검토용 `review.md`를 만듭니다. |
| `review/v01/creative.md`, `review/v01/editorial.md` | D와 E가 같은 편집본을 보고 서로의 보고서와 연출안을 열지 않은 채 각각 작성합니다. |

예를 들어 A가 기타와 드럼의 첫 응답을 `S001-C004`로 기록하면 C는 그 ID에 화면 전환을 지정합니다. E가 전환이 늦다고 지적하면 C는 `timeline.tsv`에서 최종 시각을 원본 구간과 대조해 해당 장면을 수정합니다. 챕터에는 앞부분을 잘라낸 뒤의 **최종 영상 시각**을 씁니다.

수정할 때는 이전 버전을 보존하고 최대 `v03`까지 진행합니다. 심각한 문제가 남으면 후보 영상과 사유를 전달합니다. 최종본이 확정되면 `output/ensemble-flow/<run-id>/`에 `master.mp4`와 같은 버전의 `chapters.txt`를 저장합니다.

## 새 Mac에서 환경 준비하기

전역 스킬은 이 저장소와 별도로 설치합니다. `~/.agents/skills/ensemble-flow/SKILL.md`와 Orca의 `orca-cli`, `orchestration` 가이드, 각 세션에서 쓸 모델에 접근할 수 있어야 합니다. Apple Silicon Mac에서 FFmpeg와 FFprobe, uv, Node.js와 npm을 준비한 뒤 프로젝트 루트에서 실행합니다.

```sh
uv sync --locked
npm --prefix remotion ci
mkdir -p input references
```

| 프로젝트 파일 | 제작 과정에서의 역할 |
| --- | --- |
| [AGENTS.md](AGENTS.md) | 세션별 스킬 선택 기준과 로컬 전사, 미리보기, 렌더링 명령을 안내합니다. |
| [.agents/skills/](.agents/skills/), [.claude/skills/](.claude/skills/), [skills-lock.json](skills-lock.json) | 영상 스킬 16개와 Claude용 연결을 제공하고 설치 출처와 버전을 기록합니다. |
| [.python-version](.python-version), [pyproject.toml](pyproject.toml), [uv.lock](uv.lock) | Python 3.12 환경을 복원합니다. A와 C가 음악 분석, 장면 탐색, 한국어 전사에 사용합니다. |
| [remotion/package.json](remotion/package.json), [package-lock.json](remotion/package-lock.json), [tsconfig.json](remotion/tsconfig.json) | C가 사용하는 Remotion, React, TypeScript 패키지와 실행 명령을 관리합니다. |
| [remotion.config.ts](remotion/remotion.config.ts) | FFprobe로 원본 크기와 프레임률을 읽고 `RUN_ID`와 `CUT`에 맞춰 편집 코드와 출력 경로를 선택합니다. |
| [remotion/src/index.ts](remotion/src/index.ts), [Root.tsx](remotion/src/Root.tsx) | 원본 미리보기를 등록합니다. 실제 연출 코드는 C가 각 편집본의 `remotion/index.ts`에 등록합니다. |

원본을 미리 보려면 `SOURCE=02.MP4 npm --prefix remotion run studio`를 실행합니다. `SOURCE`를 생략하면 번호가 가장 작은 원본을 엽니다.

한국어 대화가 필요한 경우 Metal과 `mlx-community/whisper-large-v3-mlx` 모델의 로컬 캐시를 준비합니다. 모델 가중치는 `uv sync`로 설치되지 않습니다. 무음과 연주를 말소리로 오인할 수 있어 원음을 듣고 자막을 확정합니다. 실제 대사와 연출용 코멘트, 악기명은 구분합니다.
