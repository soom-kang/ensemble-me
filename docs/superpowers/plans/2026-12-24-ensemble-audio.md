# ensemble-me 라이브 음향 작업 계획

2026-12-24 초안 Claude Opus 5.6 xhigh · 2026-12-25 구현 기준 개정 · 2.2.0 후보

## 2026-12-25 적용 기준

사용자가 원음 불변 규칙의 두 예외와 신규 음향 의존성 도입을 승인했다. 신규 Run의 파생 음원에만 적용한다. 기존 원본·Run·승인본은 보존한다. 아래 기준은 두 저장소가 함께 사용한다.

| 독립 리뷰 | 반영한 동작과 완료 조건 |
|---|---|
| F1 · 원음 선택 | `selected=original`이면 활성 입력은 이음 후 원음이다. 비교 당시의 `revision`, `choice`, `candidateHash`, 설정·믹스·리포트는 이력이다. 첫 곡의 기존 `mix.json.mode` 대조와 재작성을 생략한다. 비교 없는 원음이면 세 필드는 `null`이고 공통 음원 근거와 사용자 원문은 필요하다. |
| F2 · 완료 범위 | 원음도 ①에서 화면·원음, ②에서 전편, ③에서 승인 AAC 일치와 사용자 확인을 마치면 작품이 끝난다. 분리와 X/Y를 생략한 사유를 기록한다. B의 기본 출시에는 실연 분리·누출 청취, X/Y에서 B 채택, ②와 ③이 필요하다. 원음 사례만으로 Me 계획 7단계에 진입하지 않는다. C·Studio·참조는 각각 사용한 범위만 인정한다. |
| F3 · 실행 사본 | 전역 전용인 Ensemble Me에서는 설치 승인과 백업, 저장소 대조를 마친 `S="$HOME/.agents/skills/ensemble-flow"`를 쓴다. 로컬 경로를 허용하는 다른 환경에서만 `S`를 승인된 저장소의 절대 경로로 둔다. 최초 배정 전 실행 경로와 버전·내용 식별값을 `brief.md`에 고정한다. 재개 때 다르면 멈춘다. |
| F4 · 화면 수정 | 기본은 새 ②다. 1080p에만 드러난 글자·마스크 경계 등 표현 결함만, 연출·크레딧·편성·곡 순서·프레임·동기·오디오 입력과 승인 AAC가 그대로이고 수정한 720p의 해당 시점 및 다른 두 곳 이상을 대조한 경우에 한해 `approve --fix`로 ②를 생략한다. 다시 최종 조립·대조하고 ③에 알린다. 소리 변경 또는 의심이 있으면 새 ②가 필수다. |

`audio compare`가 반환한 동결 번호를 `session.json.commonRevision`에 적는다. 기존 영상이 유지되는 음향 수정에서는 새 비교 번호와 구분한다. 보정 후보는 coordinator가 성공한 귀 담당의 실제 청취 결과를 받아 `audio/<song>/heard.json`에 `mixHash`, `dispatch`, `quote`를 기록한다. `audio status`와 `audio trial`은 각각 현재 인계와 제시할 영상의 공통 음원을 대조한다.

판단 근거는 [설계서](../specs/2026-12-24-ensemble-audio-design.md)에 있다. 아래는 구현 단계에서 사용할 명령이다. `audio` 하위 명령을 추가하고 나머지 제작 명령은 기존 기능을 확장한다. `w`는 `.venv/bin/python workshop/workshop.py`, `R`은 Run root다.

## 2026-12-25 구현 상태

- 1~5단계의 제작실 코드와 [사용법](../../../workshop/AUDIO.md)을 반영했다. 프로젝트 선택 의존성으로 Demucs 4.0.1, Pedalboard 0.9.26, Matchering 2.0.6을 설치하고 `htdemucs_ft`의 가중치 네 개와 설정 파일을 로컬에 준비했다.
- [구현 독립 리뷰](../../reviews/2026-12-25-ensemble-audio-code-cold-review.md)의 첫 곡 변경 차단, 렌더 내용 재대조, 선택한 보정본의 엔진 고정을 반영했다. 원음 선택 시에도 공통 음원과 비교 이력의 근거는 보존한다.
- 전역 Flow 후보 설치와 저장소 대조까지 진행했다. 6단계 실연 제작과 7단계 출시는 미실행이다. 첫 실연에서의 청취와 실제 모델 실행, 배포 전 라이선스 검토가 남아 있다.

## 공통 원칙

- 변경 범위를 단계별로 나누고 통과한 뒤 다음으로 간다. commit과 push는 요청이 있을 때만 한다
- 검사는 제품 명령 안에 둔다. 새 테스트, 검증 스크립트, 합성·시험용 자료는 만들지 않는다
- `R`이 필요한 명령은 6단계의 허가된 제작에서 처음 실행한다. 그 전의 통과는 구현 검토이며 음질 승인이 아니다
- 문제가 생기면 해당 단계의 활성화를 보류한다. 이전 Run과 승인본은 건드리지 않는다

| 단계 | 결과 | 선행 |
|---|---|---|
| 0 | 착수 승인과 코드 대조 | 없음 |
| 1 | 화면과 소리 경로 분리 | 0 |
| 2 | 분리와 믹스 | 1 |
| 3 | 첫 곡 X/Y | 2 |
| 4 | 전편 승인과 최종본 | 3 |
| 5 | 규칙과 선언 | 3, 4 |
| 6 | 실제 제작 확인 | 5 |
| 7 | 동시 출시 | 6에서 F2의 B 출시 조건 충족 및 배포 승인 |

## 0. 착수 확인

- **대상** 저장소 전체, 읽기만
- **작업** 설계서의 함수와 실제 서명, ears 스킬 위치, 미리보기 파일명을 대조한다. 필요한 엔진의 고정 버전, Python 3.12와 Apple Silicon 호환, CPU 경로와 가속 가능 여부, 가중치 라이선스와 보관 위치, GPL 검토 결과를 적는다
- **명령** `git status`, `git log -1`, `w --help`
- **통과** 선택한 범위의 의존성, GPL 검토, 규칙 예외, 384 kbps AAC, Flow 인터페이스가 승인됨
- **실패** 필수 의존성이나 규칙이 미정이면 해당 기능은 설치나 활성화 없이 보류한다. 선택적인 Matchering 미승인은 기본 B·C 구현을 막지 않는다

## 1. 경로 분리

- **대상** `workshop/music/map.py`, `workshop/engine/song.py`. `workshop/engine/sound.py`는 변경하지 않고 재사용
- **작업** `wav_for()`에 새 Run 전용 원본 내용 대조를 더하고, 지도에서 쓴 이음 후 무페이드 PCM을 재사용한다. `Song.content()`, `engine_digest()`, `sound_file()`, `render()`에서 기존 승인 계산은 유지하고 새 화면 키와 소리 키를 나눈다
- **명령** `git diff workshop/engine`, `w render --help`
- **통과** 구버전 Run의 해시 계산과 끝 여유 2샘플이 그대로이고 페이드가 한 번만 적용됨
- **실패** 구버전 승인 해시가 달라지면 되돌린다

## 2. 분리와 믹스

- **대상** `workshop/engine/audio.py`, `audio_io.py`, `separation.py`, `mixing.py`, `workshop/workshop.py`, `pyproject.toml`, `uv.lock`의 선택 의존성
- **작업** session 대조, prepare, mix를 넣는다. 가중치는 로컬 경로에서만 읽는다. 지연, 길이, 중복 처리, 모드 상한, mono 변화를 명령 안에서 검사한다. Matchering은 `studio`이고 `reference`가 있을 때만 부른다
- **구현 순서** 먼저 Demucs 네 그룹의 분리·정렬·누출 기록을 만든다. 그 위에 Pedalboard를 쓰는 B의 차분 경로와 C의 원음 EQ 경로를 각각 넣는다. `control`에서는 stem 합산을 구조적으로 거부한다. 고정 EQ 대조안과 B·C를 같은 크기로 모니터링하고 `holds` 및 원음 예외가 있는 곡은 Matchering 출력을 제외한다. 그다음 별도 요청이 있는 `studio`와 참조 비교를 연결한다. 레퍼런스 권한, 입력 두 파일의 길이, 내부 샘플레이트 변환, 별도 limiter와 normalize 비활성화, 48 kHz 복귀·동기 대조를 하나씩 확인한다.
- **명령** `w audio --help`, `w audio prepare <R> --song S001`, `w audio mix <R> --song S001`
- **통과** 처리가 없으면 원음과 같은 PCM을 내고, `selected=null`이면 다른 곡을 거부하는 경로가 있음
- **실패** 엔진 누락이나 검사 불합격은 사유와 함께 오류로 끝내고 이전 출력을 보존한다

## 3. 첫 곡 비교

- **대상** `workshop/engine/audio.py`, `workshop/engine/listening.py`, `workshop/workshop.py`
- **작업** 구간별로 큰 쪽을 낮추고 필요한 경우 청취본 전체에 같은 감쇠를 적용해 `X.wav`, `Y.wav`, `key.json`을 새 revision에 쓴다. 첫 곡 전체 `common.m4a`, `common.json`은 동결된 페이드를 쓴다. `original`이면 공통 파일만 만든다
- **명령** `w audio compare <R> --song S001`, 이후 `w render <Work>/S001`
- **통과** 구간별 차이가 0.2 LU를 넘으면 출력하지 않고, 기존 revision을 덮어쓰지 않으며, 화면 출력에 대응이 드러나지 않음
- **실패** `selected`를 비워 두고 사유를 알린다. 원음으로 자동 결정하지 않는다

## 4. 전편과 최종본

- **대상** `workshop/engine/whole.py`, `workshop/engine/delivery.py`, `workshop/engine/song.py`, `workshop/workshop.py`
- **작업** `join()`의 누적 샘플 계산은 유지한다. `preview()`는 전편 게인과 AAC 동결을 넣고 `approve()`, `differences()`, `final()`은 `audio`를 별도로 대조한다. `inputs.json`, `approval.json`에 audio 항목을 더한다. 최종본은 승인 AAC를 복사한다
- **명령** `w assemble <R>`, ② 승인 후 `w approve <R> pNN --quote '<사용자 원문>'`, `w assemble <R> --final` 순이다. `<R>`, `pNN`, `<mp4>`는 해당 경로와 번호로 치환한다. 아래 명령은 패킷 확인용이다. 컨테이너의 edit list, 실제 유효 시작과 끝도 내장 대조가 별도로 다룬다

```sh
ffprobe -v error -select_streams a:0 -show_packets -show_data_hash sha256 -of json <mp4>
```

- **통과** 새 Run의 최종 경로에 오디오 인코딩이 없고, 승인 항목이 다르면 납품 파일을 만들지 않으며, `approve --fix`가 음향 변경을 거부함
- **실패** 재인코딩으로 우회하지 않는다. 새 pNN을 만들어 ②로 돌아간다

## 5. 규칙과 선언

- **대상** [AGENTS.md](../../../AGENTS.md), [workshop/README.md](../../../workshop/README.md). [Flow의 director.md](https://github.com/soom-kang/ensemble-flow/blob/main/references/director.md), `references/trial.md`, `references/ears.md`, `SKILL.md`는 Flow 담당과 함께 맞춘다
- **작업** 두 예외와 역할을 적고 `Ensemble audio 1`을 마지막에 선언한다
- **명령** `grep -n "Ensemble audio 1" workshop/README.md`, `w audio --help`
- **통과** 두 곳의 버전이 같고 구버전 Run에는 기존 규칙이 적용된다고 명시됨
- **실패** 규칙과 엔진이 어긋나면 선언부터 되돌린다

## 6. 실제 제작 확인

- **대상** 사용자가 허가한 새 Run 하나, 출시 전 branch
- **작업** 전곡 원음 청취 뒤 보정 경로는 선정한 첫 곡(예시 S001)에 coordinator가 prepare, ears가 mix와 청취, coordinator가 compare를 실행하고 ①에서 영상과 소리를 따로 결정받는다. 이후 나머지 곡, ② 720p 승인, 1080p, ③ 순으로 간다
- **통과** 원음은 F1·F2를 적용한다. 보정본은 ears가 stem 전후, 변화량, 완성 믹스를 stereo와 mono로 들었고, 사용자가 소리를 고르고 승인했으며, 최종본의 패킷과 타이밍이 승인본과 같음
- **실패** 결함은 해당 단계로 돌려보낸다. 적용 가능한 후보가 없으면 ①에서 사유와 대안을 알린다. 들을 수 없으면 멈춘다
- **기록** 1회차에서 작은 응답, 주선율 교대, 큰 합주 중 실제로 있는 장면의 전후 청취 결과와 준비·분리·재믹스 시간, 최대 메모리와 디스크를 남긴다. 무보정 선택도 기록한다. 지나지 않은 모드는 검증 완료로 올리지 않는다

## 7. 동시 출시

[ensemble-flow](https://github.com/soom-kang/ensemble-flow)는 README 선언과 `audio --help`를 먼저 대조한다. ensemble-me를 먼저 내고 flow를 이어서 낸다.

| ensemble-me | ensemble-flow | 동작 |
|---|---|---|
| 새 버전 | 이전 버전 | 선언 없는 Run으로 기존 경로 사용 |
| 이전 버전 | 새 버전 | 사전 대조에서 중단 안내 |
| 새 버전 | 새 버전 | 음향 지원 Run 사용 |

- **작업** 두 저장소의 출시 버전과 호환표를 기록한다. 태그, 원격 반영, 전역 설치는 각각 요청과 승인 범위 안에서만 진행한다
- **통과** 두 저장소의 명칭과 필드가 같고 GPL 검토 결과가 배포 문서에 반영됨
- **실패** Flow 출시를 멈추고 직전 호환 버전 쌍으로 새 제작을 제한한다

진행 중인 Run은 시작한 버전으로 끝내며 도중에 업데이트하지 않는다. 출시를 되돌려도 음향 지원 Run을 구버전으로 바꾸지 않는다. 해당 버전으로 마치거나 새 Run을 시작한다.
