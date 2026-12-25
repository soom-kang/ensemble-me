# ensemble-me 라이브 음향 설계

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

짝 문서는 [작업 계획](../plans/2026-12-24-ensemble-audio.md)이다. 현행 설명은 [ensemble-me](https://github.com/soom-kang/ensemble-me) v2.1.0 계열의 `89f2a5a`에 대조했다. 처리 수치는 첫 비교를 위한 제안이다.

## 1. 목표와 비목표

카메라에 녹음된 재즈 합주 한 벌에서 시점마다 바뀌는 주선율과 반주를 함께 또렷하게 한다. 방의 울림, 어택, 강약은 지킨다. 작은 음량에서도 주선율을 한 번, 반주의 리듬과 화성을 한 번 따라 들을 수 있어야 한다. 이미 둘 다 들리면 그 구간을 유지한다.

- 재녹음, 독립 트랙, 기록되지 않은 음과 파형의 생성·복원은 다루지 않는다
- 박자, 음정, 속도를 바꾸지 않는다
- 겹친 보컬과 같은 악기는 사람별로 단정하지 않고 그룹으로 처리한다
- 압축해 키운 음량을 개선으로 내세우지 않는다
- 제작 중 `input/`, `references/`, 이전 Run, 기존 컷과 승인본을 고치지 않는다
- 제작 중 다운로드, 설치, 외부 전송, 게시를 하지 않는다

## 2. 현행과 제안

| 항목 | 현행 | 제안 |
|---|---|---|
| 소리 규칙 | 원음과 음량 불변, 페이드와 분할 촬영 이음만 허용 | 음향 지원 새 Run에 가공 파생본 허용 |
| 첫 곡 ① | 영상만 제시 | 영상과 청취용 X/Y를 함께 제시 |
| 곡 소리 | `song_sound()`가 48 kHz float stereo에 이음과 페이드 적용 | 이음을 마친 무페이드 원음을 보정, 페이드는 렌더에서 한 번 |
| 승인 해시 | `Song.content()`에 화면과 소리가 얽힘 | 화면 키와 소리 키 분리 |
| 전편 소리 | `join()`이 매번 AAC 320k 인코딩 | ②에서 승인한 AAC를 최종본에 복사 |

앞의 두 예외는 [AGENTS.md](../../../AGENTS.md), [Ensemble Flow의 director.md](https://github.com/soom-kang/ensemble-flow/blob/main/references/director.md)와 `SKILL.md`, `references/trial.md`를 함께 적용한 음향 지원 Run에서 허용한다. 새 모델 세션은 없다. ears가 첫 곡의 공통 음향을 작성하고 들으며 두 감독은 이를 바꾸지 못한다. 감독이 정해지면 나머지 곡도 ears가 맡되 연출과 전체 음악적 선택은 감독이 책임진다. coordinator는 절차와 기록만 맡고 audience 검토는 한 번이다.

### 모드와 선택 기록

카메라 원음 한 벌을 다룬 직전 제안의 B와 C를 다음처럼 구분한다. `requested`는 첫 요청, `selected`는 ①에서 채택한 방식이다. `selected`만 결정 전 `null`을 허용한다.

| 값 | 원음으로 들어가는 신호 | 적용 시점 |
|---|---|---|
| `balanced` · B | 원음에 확인된 악구의 변화량만 더한다. 불안한 구간은 C 또는 무보정 | 호환되는 새 Run에서 미지정 시 기본 |
| `control` · C | 원음의 해당 시점·대역만 조절한다. 분리 파형은 합산하지 않는다 | C를 명시하면 곡 전체의 상한으로 적용 |
| `studio` | B와 같은 경로에서 편집 한도를 넓히고 자체 믹스와 선택적 레퍼런스 후보를 비교한다 | 적극적인 조정을 별도 요청했을 때만 |
| `original` | 기존 이음·페이드 외 모든 보정과 배포 게인을 끈다 | 사전 명시 또는 ①에서 선택 |

C가 더 강한 설정을 뜻하지는 않는다. 근거가 약한 구간의 C 전환·무보정은 `report.json`에 적는다. 곡 전체의 모드를 바꾸려면 사용자 결정이 필요하다. `reference`는 현재 제안 또는 선택이 `studio`일 때만 사용자가 지정한 프로젝트 루트 기준 로컬 상대경로다. 허가 범위를 벗어나는 경로와 링크, URL은 거부한다. 기본값은 `null`이다.

분리 트랙 전부를 다시 합치는 방법은 누출과 잘린 잔향이 드러날 위험이 크다. 분리 없이 스테레오만 보정하면 악기별로 가려지는 순간을 놓치기 쉽다. 이 방법은 같은 음량에서 AI 보조의 이득을 듣는 내부 대조안으로만 남긴다.

## 3. 엔진

| 엔진 | 역할 | 근거와 주의 |
|---|---|---|
| [Demucs](https://github.com/facebookresearch/demucs) `htdemucs_ft` | drums, bass, vocals, other 분리 | MIT, archived. [CLI의 기본 rescale](https://github.com/facebookresearch/demucs/blob/main/demucs/separate.py)은 stem별 배율이 달라질 수 있어 Python API의 float 출력을 사용한다. 설치한 4.0.1 CLI의 clip-mode는 rescale과 clamp뿐이므로 분리 파일을 이 CLI로 저장하지 않는다 |
| [Pedalboard](https://github.com/spotify/pedalboard) | EQ, gain, compressor | GPLv3. 로컬 처리와 연속 블록 지원 |
| [Matchering](https://github.com/sergree/matchering) | `studio`의 선택적 레퍼런스 후보 | GPLv3. RMS, 주파수, 피크, 스테레오 폭을 맞춤. 사용자가 지정하고 접근을 허가한 로컬 파일에만 사용 |

프로젝트의 `audio`와 `reference` 선택 의존성을 사용한다. `original`에는 모두 필요 없고 `balanced`와 `control`은 Demucs와 Pedalboard만 쓴다. Matchering은 레퍼런스 비교를 켠 경우에만 필요하다. 패키지와 모델 가중치는 사전 승인된 설치 단계에서만 들인다. 빠진 것이 있으면 멈추고 알리며 다른 도구로 바꾸지 않는다. GPL 두 건은 도입과 배포 전에 검토하고, 프로세스를 나눴다는 이유만으로 해결됐다고 보지 않는다.

[Bitwize의 두 스킬](https://github.com/bitwize-music-studio/claude-ai-music-skills)을 청취와 점검 순서에 반영한다. `.agents/skills/mix-engineer/`의 `SKILL.md`와 `mix-presets.md`에서 문제 진단 → 원음 속 해당 악구와 stem 단독 전후 비교 → 최소 EQ·압축 → 전체에서 누출 재확인을 가져온다. `.agents/skills/mastering-engineer/`의 `SKILL.md`와 `genre-presets.md`는 Jazz 기준과 전후 주파수·위상·모노·클릭·클리핑·무음·형식 점검에 쓴다. `analyze_mix_issues`, `polish_audio`, `master_audio`, `qc_audio`는 실제 호출하지 않는다. Suno와 MCP 실행, 앨범 상태 변경, 3초 자동 페이드, 일괄 −14 LUFS, 모델 설정은 가져오지 않는다.

## 4. 신호 처리

```text
y = x + Σ g(t) · (P(s) − s)
```

x는 무페이드 원음, s는 분리음, P는 처리, g는 악구 앞뒤를 잇는 0~1 곡선이다. stem을 다시 합치지 않으므로 분리에서 빠진 울림과 잔여음이 x에 남는다. 처리가 없으면 y와 x는 샘플까지 같다. 순수 gain이 +1.5 dB라면 변화량은 `(10^(1.5/20) − 1) × s ≈ 0.189 × s`다. 필터의 위상 변화까지 이 비율로 가정하지 않는다.

| 처리 | B의 시작 한도 | `studio`의 비교 한도 |
|---|---|---|
| EQ | 넓은 대역 ±2 dB | ±3 dB |
| 악구 음량 | ±1 dB | ±2 dB |
| Compressor | 없음 | 2대 1 이하, 감소 2 dB 이내, attack 20 ms 이상 |
| 대역 충돌 | 가리는 쪽의 겹친 대역만 1 dB까지 낮춤 | 2 dB까지 |
| 노이즈 | 지속음만 좁게 감쇠 | B와 같음 |
| Pan | 없음 | 좌우 차 1 dB까지 |
| Reverb, delay | 끔 | 기본 끔. 명시적으로 요청하고 원음이 건조할 때만 동일 신호의 짧은 반사음 한 가지를 비교 |

이미 방 울림이 있으면 인공 잔향을 더하지 않는다. 예외적으로 비교하는 wet 신호도 같은 악구에서만 만들고 잔향이 다음 구간을 침범하거나 어택이 두 번 들리면 뺀다. gate와 자동 클릭 제거는 브러시와 울림 꼬리를 자를 수 있어 끈다. 급한 저역 컷은 위상을 돌려 x에 남은 같은 음과 어긋나므로 뺀다. 압축은 좌우 중 큰 절댓값을 검출기에 보내 얻은 한 게인으로 양쪽을 조절한다. 실연에서 음상이 흔들리면 압축을 빼고 악구 음량으로 대신한다.

**입력과 분리** · 첫 오디오의 원래 채널 수, 좌우 차, 잘린 피크, 카메라 자동 게인 징후, 험과 무음부터 적는다. 모노와 사실상 같은 두 채널은 pan과 폭 조정을 끈다. 촬영 파일의 `bridge`가 끝난 동일 PCM을 한 번만 모델 입력률로 바꾸고, 겹친 창은 가중치 합이 1이 되게 잇는다. 후보를 바꿔도 같은 원음에서 출발한다. 기본 네 그룹으로 피아노와 기타를 구별할 수 없으면 `other`로 유지한다. 별도 가중치가 승인됐다면 [피아노 누출이 알려진 6s](https://github.com/facebookresearch/demucs#separating-tracks) 등 문제에 맞는 두 번째 모델 한 개만 해당 구간과 실제 앞뒤 여유를 포함해 대조한다. 한 악구의 같은 소리에 모델 둘을 중복 적용하지 않는다.

**시간과 위상** · 분리음은 48 kHz로 한 번 되돌린다. 모델 입출력 배율·채널·극성과 고정 지연을 확인하고 원음의 앞·중간·끝, 촬영 이음 양쪽의 두드러진 어택으로 대조한다. 알려진 고정 지연만 보상한다. 지연이 구간마다 변하거나 배율·위상 정렬이 불명확하면 차분 합산을 막는다. 단일 상관 최댓값으로 악기별 샘플 정렬을 단정하지 않는다.

**처리 순서** · 지속 잡음 확인 → 악구 gain → EQ → 선택적 약한 압축 → stereo balance → 선택적 공간 효과 → 차분 합산 순이다. [Pedalboard의 연속 처리](https://spotify.github.io/pedalboard/reference/pedalboard.html)는 채널 우선 float 배열로 통일한다. 첫 블록 이후 `process(reset=False)`로 잇고 짧게 반환되면 같은 상태에 여유 버퍼를 공급해 남은 출력을 회수한다. 지연 보상 뒤 원래 길이를 넘는 패딩을 버린다. 일치하지 않으면 적용을 막고 곡 사이에는 상태를 초기화한다. 같은 변화를 여러 stem에 겹치지 않는다.

| 판단 | 조건 | 행동 |
|---|---|---|
| `stem` | 단독으로 들어 악구가 이어지고 누출이 적음 | 차분식 적용 |
| `control` | 음색은 깨졌지만 시점과 가리는 대역을 확인함 | 분리음은 g(t)에만 쓰고 x의 대역을 ±1 dB 안에서 조정 |
| `hold` | 어택이 번지거나 같은 악구가 두 stem에 나타남 | 원음 유지, 이유 기록 |

**C의 독립 경로** · `mix.json.mode=control`은 `use=control`과 보류만 허용한다. 예를 들어 심벌 여운이 컴핑을 가릴 때 `drums`의 해당 대역 에너지를 평활해 원음 좌우에 같은 곡선으로 적용한다. `y=x+g(t)·(EQ(x)−x)`에서 `g`만 분리음으로 정한다. 처음에는 약 0.5 dB 감쇠, 최대 1 dB이며 stem 합산·pan·추가 잔향은 금지한다. 분리음이 거칠어도 타이밍과 가림 대역은 확인돼야 한다. 자음·컴핑까지 줄어들거나 여운이 출렁이면 원음을 쓴다. B의 같은 악구에서 C와 차분을 동시에 적용하지 않는다.

가정한 예로 frame 3600~4560, 약 60.1~76.1초에서 피아노가 주선율이라면 `other`의 2.2 kHz를 Q 0.8로 1.5 dB 올려 본다. 충분하지 않을 때만 별도로 `drums`의 7 kHz 위를 1 dB 낮춰 대조한다. `bass`는 그대로 두고 앞뒤를 15 frame, 약 0.25초로 잇는다. 뒤이어 색소폰이 `other`에 섞이면 한쪽만 올릴 수 없어 보류한다. 60 Hz 험도 베이스 B1, 약 61.7 Hz와 겹치면 건드리지 않는다.

Matchering의 [내부 기본값](https://github.com/sergree/matchering/blob/master/matchering/defaults.py)은 `internal_sample_rate=44100`, `max_length` 15분이다. [Result](https://github.com/sergree/matchering/blob/master/matchering/results.py)의 limiter와 normalize가 기본으로 켜져 있다. 전편에 걸지 않는다. `target`은 해당 곡의 무페이드 자체 믹스이고 `reference`는 사용자가 지정한 파일이다. 둘 중 하나라도 길이 제한을 넘거나 채널·스타일이 부적합하면 후보를 제외한다. 후보는 FLOAT WAV, `use_limiter=False`, `normalize=False`로 받아 48 kHz로 한 번 되돌리고 길이와 타이밍을 입력과 대조한다. 부적격이면 적용하지 않는다. ears가 같은 크기로 맞춘 자체 믹스와 비교해 하나만 남긴다. 중저역이 비거나 좌우 폭·강약이 부자연스러우면 제외 이유를 알린다. 레퍼런스가 없으면 자체 믹스만 쓴다. 참고 파일의 파형을 옮기거나 외부에서 찾지 않는다.

## 5. 모듈과 파일

| 대상 | 변경 |
|---|---|
| `workshop/engine/audio.py`, `audio_io.py` | session, 원본·승계·버전 대조, 입출력, 측정과 진행 상태 |
| `workshop/engine/separation.py`, `mixing.py` | 로컬 분리와 정렬, 악구별 B·C·Studio, 참조 비교 |
| `workshop/engine/listening.py`, `delivery.py` | 내부 청취본, X/Y와 공통 AAC, 전편 게인과 패킷·시점 대조 |
| `workshop/engine/sound.py` | 기존 파일은 그대로 두고 `song_sound()`의 무페이드 결과와 `taper()` 재사용 |
| `workshop/engine/song.py` | `sound_file()`이 모드에 맞는 소리 선택, 키 분리 |
| `workshop/engine/whole.py` | 전편 게인, AAC 동결과 복사, 승인 대조 |
| `workshop/workshop.py` | `audio` 명령 |

`workshop/music/map.py`는 새 Run에서만 캐시 내용 확인을 더하고 `wav_for()`의 페이드 0 원음을 입력으로 쓴다. 128k MP3는 ears 청취용이다. 첫 곡을 정하면 coordinator가 `R/audio/session.json`을 만든다. 요청이 없으면 `balanced`이고 `requested`는 이후 바꾸지 않는다.

```json
{"audioVersion":1,"requested":"balanced","selected":null,"firstSong":"S001","reference":null,"commonRevision":null}
```

`R/audio/S001/mix.json`의 최소 예시다. 시간은 곡 기준 60000/1001 fps의 반열린 frame 범위, 크기는 dB, 주파수는 Hz다. 원음 지도의 초는 가장 가까운 frame으로 한 번 변환한다. `fadeFrames`는 보정량의 전환 길이다. 곡 페이드와 별개다.

```json
{
  "mixVersion": 1, "song": "S001", "mode": "balanced",
  "moves": [{
    "use": "stem", "stem": "other", "role": "lead",
    "startFrame": 3600, "endFrame": 4560, "fadeFrames": 15,
    "eq": [{"type": "peak", "hz": 2200, "q": 0.8, "db": 1.5}],
    "why": "피아노 어택이 심벌에 묻힘"
  }],
  "holds": [{"startFrame": 4560, "endFrame": 5200, "why": "색소폰과 피아노가 섞임"}],
  "compare": [{"startFrame": 3300, "endFrame": 4500}]
}
```

**보컬과 반주의 예** · 첫 절의 가사 끝이 이미 명료하면 보컬 gain은 유지한다. 보컬이 쉬는 시점에 `vocals`에서 색소폰이나 심벌까지 또렷하게 들리면 그 stem을 키우지 않는다. 피아노와 기타가 같은 `other`에 겹치면 대역을 확인한 뒤 C로 심벌 여운만 낮춰 본다. 베이스가 솔로를 받으면 `bass` 어택만 +0.5 dB부터 비교하고 킥이 두 번 들리면 취소한다. 개인 식별은 확인된 편성의 ID와 실제 청취 근거로 제한한다.

`R/audio/S001/mix.wav`는 무페이드 48 kHz float stereo다. 같은 폴더의 `report.json`에는 `sourceKey`, `parts`, 모델 설정·장치·처리 시간, 누출·정렬 지표와 청취 대상 구간, 엔진, 가중치, 입력 PCM, 출력의 해시와 구간별 변화량, LUFS-I, dBTP, mono 변화, 보류 사유를 담는다.

## 6. 상태와 재실행

| 상태 | 판별 | 허용 |
|---|---|---|
| 구버전 | 기존 버전 근거가 있고 `brief.md` 선언·packet 표식·session 모두 없음 | 기존 경로, 필드 소급 금지 |
| 후보 | `selected=null` | `firstSong`만 보정 |
| 결정 | `selected`와 ① 결정·감독 승계 확인 | 나머지 곡과 전편 |
| 승인 | `approval.json`에 audio 항목 | 최종본 |

새 Run은 `Ensemble format 2`와 별개로 `workshop/README.md`의 `Ensemble audio 1`과 `workshop.py audio --help`의 같은 버전을 확인한다. 선언 후 첫 곡 미정까지는 session 없이 원음 지도를 만든다. 첫 곡을 정한 뒤 선언과 session 중 하나만 있으면 누락으로 보고 멈춘다. Orca 소유인 `run.json`은 고치지 않는다. JSON과 WAV는 임시 파일에 쓴 뒤 `os.replace()`로 바꾸고 `report.json`을 마지막에 쓴다. 같은 곡의 동시 쓰기를 막고 해시가 맞지 않으면 미완료로 둔다. 엔진은 `ready`와 함께 파일·해시를 반환하거나 `blocked`와 원인을 반환한다. 완료 시 종료 코드 0, 차단 시 비영이다. 기계 검사가 끝나도 청취 전까지는 후보 상태다. ears는 청취 후 구간과 결론을 별도 `worker_done`으로 돌려보내고 coordinator가 그 기록을 해당 해시와 연결한다.

소리만 바뀌면 `renders/720.silent.mp4`를, 화면만 바뀌면 `mix.wav`를 재사용한다. 기존 `Song.engine_digest()`는 `sound.py`까지 읽는다. 기존 버전 계산을 보존하고 새 경로에서만 음향 전용 plan 필드를 화면 키에서 분리한다. 시각 효과에도 쓰이는 페이드는 화면 키에 남긴다. 새 결합 키는 화면·소리 키와 크기·구간을 모두 포함해 오래된 유성 영상을 반환하지 않게 한다.

`sourceKey`는 Run, 경로, 크기, mtime, parts를 반영한다. 분리 캐시는 원본 내용·이음 후 PCM SHA-256, 모델·가중치·추론 설정과 구간에 묶는다. 믹스 키는 분리 키, 사용한 지도·편성, 설정, DSP 버전과 참조 파일 해시를 더한다. gain만 고치면 분리는 재사용한다. 원본 내용이 바뀌면 같은 경로여도 캐시와 청취를 무효화한다. 묵은 `wav_for()`를 가리키지 않도록 새 경로의 원본 내용 검증을 지도 준비부터 적용한다. 추론은 한 곡씩 하고 시간·메모리·디스크와 캐시 적중 여부를 기록한다.

**2026-12-25 코드 리뷰 반영** · 첫 곡 동결 뒤에는 매 단계에서 원본 내용·구간·페이드를 대조한다. 달라지면 후속 배정과 다른 곡의 처리를 막는다. 이전 기록을 보관하고 `selected`, `decision`, `commonRevision`을 함께 비운 뒤 첫 곡을 갱신한다. 보정 결정의 모델과 실제 패키지는 사용자가 고른 비교 번호의 `key.json`에서 `mixVersion`과 `reportHash`로 찾은 불변 리포트를 기준으로 삼는다. 원음 결정에는 이 의존성이 없다. `audio trial`은 감독의 최신 렌더 경로·해시와 현재 `Song.content()`까지 재계산해 대조한다. 익명본은 쌍으로 대조하고 Flow가 해당 원본들과 결합한다.

## 7. 첫 곡 비교

여기서 `w`는 `.venv/bin/python workshop/workshop.py`, `R`은 Run 루트다. coordinator가 `w audio prepare <R> --song S001`로 진단과 분리를 담당한다. ears가 `mix.json`을 쓰고 `w audio mix <R> --song S001` 결과를 청취한다. coordinator가 `w audio compare <R> --song S001`을 실행한다. 세 명령은 프로젝트 루트에서 실행한다.

X/Y는 원음과 유효한 개선 후보 하나다. 작은 반주·주선율 교대·큰 합주를 각각 약 20초씩 고른다. 없는 장면은 생략한다. 동일 순서와 구간 경계를 표시해 X.wav, Y.wav 한 쌍으로 만든다. 각 구간의 LUFS-I가 유효하지 않으면 다른 구간을 택하고 불가능하면 비교를 보류한다. 같은 구간마다 큰 쪽을 낮추고 필요한 경우 두 청취본에만 같은 감쇠를 더해 −1 dBTP 이하와 0.2 LU 이내로 맞추고 페이드도 같게 한다. 대응은 `R/audio/compare/<revision>/key.json`에 고정하고 coordinator만 본다. 스테레오 전체만 보정한 대조안은 내부 비교용이다. `requested`가 `original`이면 X/Y 없이 ①에서 원음 사용을 확인받는다.

감독이 미정이면 두 익명 영상에 같은 제안 후보를 넣는다. 사용자는 영상과 소리를 따로 고르며, 둘 다 정하기 전에는 다른 곡을 믹스하지 않는다. 결과는 `selected`에, 사용자 말과 revision, 구간 예외는 `brief.md`에 남긴다. 시안과 다른 소리를 골랐다면 ②에 반영한다.

**첫 곡 공통 소리** · 첫 곡의 원음 지도와 `songs.json.parts`만으로 작업한다. 감독의 `plan.json`은 아직 필요 없다. 공통 페이드는 초 단위로 시작 0.036, 끝 0.18을 제안하고 다른 값이 필요하면 동결 전에 합의한다. 엔진이 최종 구간 길이에 맞춰 곡마다 한 번만 적용한다. `audio compare`가 X/Y와 별개로 보정 후보 전체의 공통 AAC와 프레임·페이드·해시를 `R/audio/compare/<revision>/common.m4a`와 `common.json`에 동결한다. 두 감독은 대응표에 접근하지 않고 이 공통 파일만 사용한다. 원음 경로에서는 coordinator가 `audio compare`를 원음 동결 전용으로 실행해 공통 파일 두 개만 만든다. 동결 revision은 `brief.md`와 `session.json.commonRevision`에 별도로 기록한다. 첫 곡 동결 AAC는 전편 승인용 AAC와 분리한다. 공통 음향에서 클리핑 위험이 있으면 보정 후보만 안전하게 감쇠해 값을 남긴다. 원음은 자동 감쇠하지 않는다. 영상은 선택용 비교 게인을 사용하지 않는다. 후보를 다시 제시해도 이미 보여 준 영상은 보존하고 달라진 소리를 안내한다.

**원음 경로** · `original`이 처음부터 지정됐거나 비교 불가 후 사용자가 명시적으로 원음으로 진행해 `offeredMode=original`이면 분리·믹스·X/Y를 건너뛴다. 공통 원음과 페이드로 영상만 만들고, ①에서 영상과 원음 유지를 확정한다. X/Y에서 원음을 고른 경우도 이후 곡에 분리나 믹스를 요구하지 않는다. `original`은 기존 48 kHz stereo 320k AAC와 음량을 유지하며, ② 승인과 최종 오디오 복사는 새 계약을 따른다.

### ①의 공통 인계

1. coordinator가 `brief.md`에 선언·요청·버전과 첫 곡을 기록한다. `session.json`은 첫 곡 확정 후 한 번 만든다. 새 비교를 허락받아 요청과 다른 모드를 제시하면 `brief.md`에 이유와 발언을 남기고 `session.json.offeredMode`를 쓴다. 없으면 `requested`와 같다. `reference`를 다른 모드로 가져가지 않고 이력에만 보존한다. `selected=null`일 때만 제안 모드를 바꿀 수 있다. 보정 경로에서만 `mix.json.mode`를 현재 제안 또는 ① 이후의 선택과 대조한다. 원음을 고르면 F1을 따른다.
2. `R/audio/compare/r01/`부터 차례로 새 폴더를 쓴다. coordinator 전용 `key.json`에 revision, 곡 ID, 원음·후보 해시와 모드, X/Y 매핑, 시작·끝 frame, 구간별 감쇠량과 재측정 LUFS, 두 WAV 해시를 고정한다. 한 번 무작위로 정한 원음 쪽 문자는 같은 곡의 후속 revision에서도 유지한다. 영상 번호와 별개다.
3. 사용자가 양쪽을 모두 정하면 coordinator가 `brief.md`에 날짜·발언 원문·영상 선택·소리 문자·실제 모드·revision·예외 범위를 남긴다. `session.json`에 `decision` 객체와 `selected`를 함께 원자 저장한다. `decision`의 필드는 `video`(1, 2 또는 `"single"`), `revision`, `choice`(X 또는 Y), `quote`, `exceptions`(곡 ID와 반열린 frame 범위), `sourceHash`, `candidateHash`다. 비교가 없으면 `revision`, `choice`, `candidateHash`는 `null`이고 원음만 선택할 수 있다. X/Y의 원음 쪽은 `original`, 다른 쪽은 해당 revision의 실제 후보 모드다. 불일치하면 진행을 막는다.
4. 익명 영상이면 `trial choose 1` 또는 `trial choose 2`가 결정과 일치하는지 확인한 후에만 선택한 폴더를 `film/`으로 승계하고 감독을 공개한다. 단일 영상은 기존 `film/`을 쓴다. 발언은 날짜와 함께 `style/DIRECTION.md`에도 그대로 남긴다. ① 기록과 감독 승계가 모두 확인돼야 다른 곡 작업을 허용한다. 중간에 끊기면 결과를 먼저 대조해 완료된 복사를 반복하지 않는다.
5. 첫 곡 원본·`parts`가 바뀌거나 사용자가 방향 자체를 바꾸면 앞선 결정을 이력으로 보존하고 `selected=null`로 돌아간다. 새 근거로 ①을 다시 연다. 같은 방향의 국소 수정은 ②에서 확인한다. 승인된 경로나 보여 준 파일은 덮어쓰지 않는다.

### 경계 상황의 판단 기준

- **내부 대조** · ears가 첫 곡의 동일 구간에서 `audio mix`가 제공하는 내부 모니터 출력을 사용한다. 원음, 원음 전체에 넓은 고정 EQ 한 곳만 ±1 dB 안에서 적용한 대조안, AI 후보 순으로 같은 크기에서 번갈아 듣는다. 대조안은 stem·시간 자동화·참조를 쓰지 않는다. 대조 EQ가 불필요하면 원음이 대조안이다. 별도 시험 파일은 남기지 않는다. 두 기준보다 개선이 없는 후보는 보류한다.
- **원음 예외** · 한 Run의 보정 방향은 하나다. ① 이후 개별 곡을 다른 모드로 올리거나 내리지 않는다. 예외는 `decision.exceptions`에 `song`, `startFrame`, `endFrame`, `quote`를 기록한 무보정 구간만 허용한다. 한 곡 전체라면 `[0, frames)`로 사용자 동의를 남기고 `mix.json.mode`를 유지한 채 변화량을 전부 끈다. 전편 게인은 적용된다. 곡 일부의 안전상 보류는 `holds`로 별도 기록한다. 전체가 보류되면 같은 예외 동의를 받는다.
- **레퍼런스 한계** · Matchering은 곡 전체를 바꾼다. `hold` 또는 원음 예외가 하나라도 있으면 그 결과를 채택하지 않는다. 그 외에도 자체 믹스와 음량을 맞춘 후 악구별 추가 음량 차 1 dB 이내, 저·중·고 대역별 평균 에너지 차 1 dB 이내, 모노·위상·어택·강약 유지, 동일 길이와 타이밍을 모두 확인해야 한다. 이는 앞선 stem 조작 한도와 별개의 후보 검사다. 하나라도 불명확하면 자체 믹스를 유지하고 이유를 적는다. ①의 선택 후보가 이 사유로 달라지면 변경 구간을 알리고 다시 듣는다.
- **① 재개** · 감독 공개 뒤에는 같은 감독과 영상 선택을 유지하며 재추첨이나 `trial choose` 재실행을 하지 않는다. 소리 방향만 바뀌면 소리만 다시 묻는다. 원본이나 `parts`가 달라지면 같은 감독의 새 720p와 해당 소리를 다시 확인한다. ①이 다시 닫힐 때까지 다른 곡의 새 작업과 전편 조립을 막는다.
- **기록과 재생성** · `mix.wav`는 작업용 현재본이다. 비교·승인에 쓰인 설정, 리포트와 PCM은 해시로 식별하는 불변 사본을 확보한다. ①에서 선택한 영상·소리와 예외를 재현하고 같은 소리를 이중 처리하지 않는다. 이미 보여 준 미리보기·최종본은 새 버전 경로로만 갱신한다.

## 8. 전편과 승인

곡별 WAV는 누적 `samples(frame)` 차로 읽고 끝 여유 2샘플을 유지한다. 보정 경로는 주파수 분포와 모노, 단기 음량, LRA, 곡간 낙차를 보고 거슬리는 부분을 해당 곡 믹스에서 먼저 고친다. 전편에는 [FFmpeg loudnorm](https://ffmpeg.org/ffmpeg-filters.html#loudnorm)의 입력 통계에서 LUFS-I, true peak, LRA만 읽는다. 필터 출력은 버리고 원 PCM에 공통 게인 하나만 적용한다. 측정 불능 또는 비유한 샘플은 중단한다. 적용 게인은 −16 LUFS-I까지 필요한 양과 −2 dBTP까지 남은 양 중 작은 값이다. −21 LUFS-I, −5 dBTP라면 3 dB만 올려 −18 LUFS-I로 둔다. `original`은 음량을 바꾸지 않는다.

보정본에는 [YouTube 인코딩 안내](https://support.google.com/youtube/answer/1722171?hl=ko)를 참고해 AAC-LC stereo 48 kHz, 384 kbps를 제안한다. −16 LUFS-I와 피크 상한은 내부 출발점이며 서비스 의무값이 아니다. 전편 PCM에서 한 번 인코딩한다. 디코딩 후 −1 dBTP를 넘으면 ② 전에 PCM 게인을 낮춰 다시 만든다. 재시도에도 초과하면 중단한다. `original`은 수치와 기존 왜곡을 보고하고 자동 보정하지 않는다. `R/previews/pNN/inputs.json`의 audio 항목에는 선택 기록, 순서, 곡별 PCM 해시·설정·페이드와 시작 샘플, 게인, 인코더 설정, 스트림 구성, AAC 패킷 해시와 개수, time base, PTS·DTS·duration, priming, 끝 패딩, edit list를 적는다.

② 720p를 소리와 함께 명시 승인하면 `approval.json`에 같은 항목을 남긴다. 360p와 개발용 승인은 납품의 근거로 받지 않는다. 최종본은 1080p 화면에 승인 AAC를 stream copy하고 패킷과 타이밍을 대조한다. 승인 전과 최종 조립 전 입력을 다시 대조한다. 최종 임시 파일에서 승인본과 같은 순서의 패킷 바이트, 코덱 초기화 정보, 공통 시간축으로 환산한 각 재생 시점과 길이, 첫 유효 샘플·마지막 유효 샘플, 총 frame과 곡 시작점이 일치해야 한다. AAC 인코더의 선행·끝 패딩은 표시 구간에서 제외하고, 한 패킷 차이도 자동 허용하지 않는다. 불일치 시 최종본을 배치하지 않는다. 곡 순서, 길이, 페이드가 바뀌면 소리를 새로 만들어 ②로 돌아간다. 화면만 바뀌면 승인 오디오를 유지하고 F4의 예외에만 ②를 생략한다. `approve --fix`는 audio 항목이 달라지면 거부한다. ③에서 `master.mp4`와 `chapters.txt`를 확인한다.

## 9. 판단과 실패

| 듣고 판단 | 기계로 검사 |
|---|---|
| 주선율과 반주가 함께 들리는가 | 형식, 길이, 클리핑, 무음 |
| 어택과 울림 꼬리가 이어지는가 | 지연, 이음과 곡 경계의 클릭 |
| 물결치거나 두 겹으로 들리는가 | 구간별 변화량과 모드 상한 |
| 강약과 mono의 주선율이 남는가 | LUFS-I, dBTP, 위상, mono 변화 |

원음과 보정본을 같은 크기로 듣고 주선율·반주 중 한쪽 이상이 개선되며 다른 쪽은 유지되고 새 잡음도 없어야 제안한다. 동률이면 덜 처리한다. 변화량 절반 → 문제 대역만 → 제어만 → 해당 구간 원음 순으로 물러난다. 측정 통과만으로 승인하지 않는다. 들을 수 없는 담당은 추측하지 않고 청취 가능한 담당에게 넘기거나 멈춘다.

| 실패 | 행동 |
|---|---|
| X/Y 생성 불가 | 사유를 알리고 `selected=null` 유지 |
| 전체 모드 변경 필요 | 사용자에게 알리고 ①에서 다시 제안한다. 다른 곡 한 곡만 문제라면 해당 곡을 보류하고 예외를 확인한다 |
| 일부 구간 미달 | 원음을 유지하고 `holds`에 기록 |
| 승인 AAC 누락·불일치 | 재인코딩 금지. 해시가 같은 사본을 복원하거나 새 pNN으로 ② 진행 |

## 10. 착수와 완료

작품 완료와 B 출시 판단은 F2에 따라 분리한다. 배포 전 선택 의존성의 GPL 및 모델 사용 조건을 별도로 확인한다. 안 거친 모드·의존성·복구 경로는 미확인이다. 별도 시험 자료나 검증 스크립트는 만들지 않는다.
