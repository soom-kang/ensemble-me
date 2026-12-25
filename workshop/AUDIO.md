# Ensemble audio 1 · 합주 녹음에서 전편까지

카메라 한 대의 합주를 듣고 주선율과 반주를 각각 따라가기 어려운 악구만 바꾼다. 원본과 원음 지도는 보존한다. 악기군 안의 여러 사람을 구분하지 못하면 함께 두고, 녹음되지 않은 소리를 만들지 않는다. [설계서](../docs/superpowers/specs/2026-12-24-ensemble-audio-design.md)와 [작업 계획](../docs/superpowers/plans/2026-12-24-ensemble-audio.md)에 적용 범위가 있다.

## 제작 전에만 준비할 것

- 원음은 기본 의존성으로 동작한다. 보정에는 Python 3.12 환경에서 `uv sync --locked --inexact --extra audio`를 쓴다. Studio에서 참조를 비교할 때만 `--extra reference`도 넣는다. 제작 중에는 설치와 다운로드를 중단한다. 재배포 전 Pedalboard와 Matchering의 GPLv3 조건과 모델 배포 조건을 확인한다.
- [Demucs](https://github.com/facebookresearch/demucs)의 공식 `htdemucs_ft` 모델만 쓴다. 전체 파일의 SHA-256은 [separation.py](engine/separation.py)에 고정했다. 비어 있는 전용 디렉터리에 최초 한 번만 아래처럼 준비한다. 대체 위치는 `ENSEMBLE_DEMUCS_REPO`에 절대 경로로 지정한다. 모델과 작업 PCM은 Git에 넣지 않는다.
- FFmpeg와 ffprobe를 사용한다. Codex 보안 구역에서 PyTorch를 시작할 수 없는 환경에서는 제작실 렌더와 같이 `audio prepare`의 실행 승인을 사용한다. 권한·모델이 없거나 읽기가 실패하면 멈추고 알린다.

```sh
mkdir -p work/models/demucs
cp -n .venv/lib/python3.12/site-packages/demucs/remote/htdemucs_ft.yaml work/models/demucs/
curl --fail --show-error --remove-on-error --output-dir work/models/demucs --remote-name-all \
  'https://dl.fbaipublicfiles.com/demucs/hybrid_transformer/{f7e0c4bc-ba3fe64a,d12395a8-e57c48e6,92cfc3b6-ef3bcb9c,04573f0d-f3cf25b2}.th'
```

## 진행 담당이 여는 순서

프로젝트 루트에서 [제작실 명령](README.md)의 `w`를 쓴다. `$R`은 현재 `work/ensemble-flow/<run>`의 절대 경로다. `S001`은 실제 첫 곡 ID로 바꾼다. 각 음향 명령은 종료 코드 0과 JSON의 `status=ready`가 함께 와야 다음으로 넘어간다. `blocked`나 실패가 나오면 원인을 해결하고 그 단계부터 재개한다. ready는 그 단계가 처리됐다는 뜻이다. 청취와 승인은 따로 남긴다.

1. 전역 설치를 승인하고 백업·대조한 사본에 한해 `S="$HOME/.agents/skills/ensemble-flow"`로 둔다. `bash "$S/scripts/dispatch.sh" --identity`의 세 줄을 최초 배정 전에 `$R/brief.md`에 그대로 한 번만 넣는다. 재개 시 경로·버전·해시가 다르면 멈춘다. 새 패킷에도 `Ensemble audio 1`을 한 줄로 쓴다. 예전 Run에는 소급하지 않는다.
2. 편성 확인, `map prepare`, `map measure`, 모든 곡의 원음 청취와 지도 작성을 마친다. 첫 곡 선정 전 `w audio status "$R"`의 단계는 `map`이다. 선정 후 brief에 `First song: S001`을 적고 진행 담당만 `$R/audio/session.json`을 만든다. 같은 폴더 안에서 임시 파일을 완성한 다음 원자적으로 교체한다.

```json
{"audioVersion":1,"firstSong":"S001","requested":"balanced","selected":null,"reference":null,"commonRevision":null}
```

3. 최초 요청과 첫 곡은 엔진이 `audio/request.json`에 보관한다. 사용자가 다른 제안을 허용한 경우에만 결정 전에 `offeredMode`를 추가하고 이유와 발언을 brief에 남긴다. Studio 밖에서는 `reference`를 비운다. 공통 `fade`의 기본값은 초 단위 `{"in":0.036,"out":0.18}`이다.
4. 보정이면 `w audio prepare "$R" --song S001`의 원음·분리 폴더·진단을 같은 귀 담당에게 넘긴다. 담당자는 아래 방법으로 보정하고 듣는다. 원음만 제시하면 분리·믹스·청취본 비교를 생략하고 이유를 기록한다.
5. `w audio compare "$R" --song S001`가 돌려준 `revision`을 `commonRevision`에 넣는다. 감독들은 `audio/compare/rNN/common.m4a` 하나로 작업한다. 영상이 그대로인 소리 재비교는 기존 `commonRevision`을 유지하고 새 X/Y의 번호를 별도로 쓴다. 제시한 파일은 교체하지 않는다.

## 귀 담당의 악구별 믹스

`audio prepare`가 반환한 원음부터 듣는다. 드럼·베이스·보컬·나머지 네 그룹을 원음 속에서, 이어서 따로 듣고 누출과 어택을 확인한다. Bitwize의 `mix-engineer`와 `mastering-engineer`는 진단과 청취 절차만 참고한다. 다음은 `$R/audio/S001/mix.json`의 예다. 실제로 들은 범위와 이유를 적는다.

```json
{
  "mixVersion": 1, "song": "S001", "mode": "balanced",
  "moves": [
    {"use": "stem", "stem": "other", "role": "lead", "startFrame": 3600,
     "endFrame": 4560, "fadeFrames": 15, "why": "피아노 어택이 심벌에 묻힌다",
     "eq": [{"type": "peak", "hz": 2200, "q": 0.8, "db": 1.5}]}
  ],
  "holds": [{"startFrame": 4560, "endFrame": 5200, "why": "다음 주선율과 반주가 같은 그룹이다"}],
  "compare": [{"startFrame": 3300, "endFrame": 4500}],
  "baseline": {"hz": 2200, "db": 0.5}
}
```

- 모든 범위는 곡 시작을 0으로 한 60000/1001 fps의 `[startFrame,endFrame)`이다. 양 끝에서 각각 `fadeFrames`만큼 잇는다. 최소 1 frame으로 두 번 들어갈 길이를 확보한다. `holds`와 겹치지 않게 한다. 같은 시간에 다른 그룹을 조절할 때는 서로 다른 문제일 때만 차분을 더한다. 같은 그룹을 중복 처리하거나 `control`과 겹치지 않는다.
- B `balanced`는 `drums|bass|vocals|other` 중 확실히 들리는 그룹의 변화량만 원음에 더한다. `gainDb`는 ±1, EQ는 최대 세 밴드의 절댓값 합 2 dB 이내다. `peak`의 Q는 0.3~1.4, `lowShelf|highShelf`는 0.3~0.70711이다. `role=mask`는 가리는 쪽만 한 밴드 감쇠한다. `role=noise`는 지속음이 확인된 경우에만 `notch` 한 곳을 Q 8~40, 최대 2 dB 감쇠한다.
- C `control`은 분리음으로 시간별 세기를 읽고 원음의 `peak` 한 곳만 ±1 dB 안에서 바꾼다. `use=control`에 gain, pan, 압축, 반사음을 넣지 않는다. B의 불확실한 악구에서도 이 방식이나 보류를 선택한다.
- 요청한 `studio`는 gain ±2, EQ 합 3, `panDb` ±1 이내다. 모노성 녹음에서는 pan을 끈다. `compressor`는 `thresholdDb` −80~0, `ratio` 1~2, `attackMs` 20~1000, `releaseMs` 20~3000으로 좌우에 같은 감쇠를 최대 2 dB 적용한다. 건조한 녹음에만 요청에 따라 짧은 반사음 하나를 `reflection`에 `delayMs` 5~30, `db` −60~−18, `dryConfirmed=true`, `quote`와 함께 지정한다.
- Studio 참조는 사용자가 지정하고 허용한 로컬 파일의 프로젝트 상대 경로만 받는다. 링크와 URL은 거부한다. 양쪽 모두 stereo, 15분 이내여야 한다. 보류나 원음 예외가 있으면 제외한다. 기본 `referenceChoice`는 `self`다. 실제 청취 후 채택할 때만 `referenceChoice`를 `reference`로 바꾸고 `referenceReview`에 `report.mix.reference.pcmHash`의 값을 `pcmHash`로, 판단 이유를 `why`로 적어 다시 믹스한다.

`w audio mix "$R" --song S001` 후 `report.json`의 현재 `files`에 든 파일만 사용한다. 48 kHz float stereo `mix.wav`의 마지막 두 샘플은 조립 여유다. 원음과 처리 결과는 `source.wav`, `candidate.wav`로 비교한다. 첫 곡은 같은 악구 1~3개를 각 1~60초, 가능하면 잔잔한 반주·주선율 교대·큰 합주 각 20초로 고른다. `baseline`을 적으면 넓은 고정 EQ 한 곳만 적용한 `baseline.wav`도 제공한다. 생략하면 원음이 대조안이다. 참조 후보는 `reference.wav`, 참조를 채택한 경우 자체 믹스는 `self.wav`다. 주선율과 반주 중 적어도 하나가 두 기준보다 나아지고 다른 쪽과 현장감이 유지되는지 듣는다. 물결 소리, 겹친 타격, 음상 이동과 모노 손실도 확인한다. 들을 수 없으면 중단한다.

성공한 `worker_done`과 해당 결과를 확인한 진행 담당만 `audio/S001/heard.json`에 `mixHash`, `dispatch`, `quote`로 리포트의 해시·배정 ID·실제 청취 결과를 기록한다. ① 이후 첫 곡 믹스가 달라지면 다시 듣고 `revisionOf`에 선택 당시 `candidateHash`를 넣는다. 이후 곡도 곡별로 준비·믹스·청취를 반복한다. 이미 동결한 `versions/`와 비교 이력은 보존한다.

## 선택과 납품

① 첫 곡의 720p는 `w audio trial "$R" --song S001 --video "<영상 경로>"`로 공통 AAC와 대조한다. 두 편이면 `--video`를 한 번 더 쓰며 Flow의 `trial publish`가 익명본도 대조한다. 소리는 별도로 구간별 차이가 0.2 LU 이내인 X/Y를 제시한다. `key.json`은 진행 담당만 읽는다. 한쪽 답이 없으면 그 선택만 다시 묻는다.

`selected`와 `decision`을 함께 적는다. `decision`에는 `video`(1, 2 또는 `"single"`), `quote`, `sourceHash`, `revision`, `choice`, `candidateHash`, `exceptions`가 필요하다. X/Y 중 원음을 고른 경우에도 비교 번호와 문자, 후보 해시는 그대로 두고 `selected=original`로 정한다. 비교 없는 원음만 세 필드를 null로 둔다. 원음 선택 시 이전 믹스는 이력이다. 보정 경로의 `exceptions`는 동의받은 무보정 구간마다 `song`, `startFrame`, `endFrame`, `quote`를 적는다. 해당 moves를 제거하고 다시 믹스한다. 곡 전체는 전 범위 동의가 필요하다. 감독 승계와 결정이 모두 끝나야 다른 곡을 시작한다.

② `w assemble "$R"`로 전편을 만든다. 보정은 −16 LUFS-I와 −2 dBTP 중 먼저 닿는 한계까지 공통 게인을 적용한다. 48 kHz AAC-LC 384 kbps로 인코딩하고 디코딩 후 −1 dBTP 초과 시 게인을 낮춰 한 번 더 만든다. 원음은 게인을 바꾸지 않고 320 kbps를 사용한다. 화면과 소리를 승인받은 뒤에만 `w approve "$R" pNN --quote "<사용자 원문>"`을 실행한다.

③ `w assemble "$R" --final`은 1080p에 승인 AAC를 복사하고 패킷과 유효 시점을 대조한다. 다시 만들 때 이전 납품본은 보존한다. 1080p에서만 보이는 표현 결함은 수정한 720p에서 그 지점과 다른 두 곳 이상을 대조한 뒤에만 `approve --fix`를 검토한다. 소리·타이밍·연출·크레딧·편성이 바뀌었거나 같은지 불명확하면 반드시 ②로 돌아간다. 최종 확인과 게시는 각각 사용자가 결정한다.
