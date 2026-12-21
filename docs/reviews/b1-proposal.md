# Ensemble Me · B-1 설계 검토본
독자는 고정 카메라 합주 영상의 편집자와 구현자다. 이 설계는 배정 및 검증 기준이며 실행 매뉴얼은 아니다.
기존 ensemble-flow가 유일한 총괄이다. A Gemini 4 Neon high는 레퍼런스 캐시가 불충분할 때 rea-video의 샷·레이어 분석과 직접 프레임 확인으로 근거, 시각, 음악 단서, 한 카메라 적용 한계를 analysis/references.md에 요약한다. CLI가 없으면 기존 관찰 도구로 확인한 범위만 적는다. H는 분류만 한다.
B Opus 5.5 xhigh는 이야기와 감정, 시선과 비울 구간을, C Astra xhigh는 구도와 효과를 독립 제안한다. C는 Shotcraft의 단일 카드와 demo, 로컬 Registry를 참고한다. 통합한 direction/edit.tsv의 origin에 cue별 의도, 엔진, 효과 출처와 대안을 남기고 B가 누락을 한번 확인한다. OpenMontage 5개 문서에서는 시선, 호흡, 밀도, easing, 피부톤 검토만 선별한다. 무음 삭제, 원음 변조, 일괄 30fps 변환은 금지한다.
B-1에서 C가 원본 화면과 시간표를 관리한다. 기존 Remotion 그래픽과 Blue Jazz를 유지한다. HyperFrames는 선택한 특수 타이포그래피 및 모션만 투명 무음 레이어로 로컬 렌더한다. 원본·음원은 엔진에 보내지 않는다. 다운로드, 외부 통신, telemetry, 별도 worker 금지. media-use는 허가된 로컬 처리만, 색보정 중첩 금지. Remotion Studio로 자체 미리보기, remotion-render로 정지 프레임과 레이어 확인, FFmpeg로 원음 결합한다.
레이어는 편집 화면과 같은 크기, 시작 0, 고정 fps, straight alpha PNG 시퀀스와 별도 cue 구간으로 전달한다. C는 최종 화면 PTS t가 [start,end)에 있을 때만 floor((t-start)*fps)번째 프레임을 보정 후 그래픽 단계에 합성한다. 원본 영상 PTS와 오디오 스트림을 유지한다. 누락, 알파 손실, 시간표 차이, 로컬 실행 불가 시 해당 효과를 거부하고 Remotion 대안으로 재검사하거나 중단한다. 기존 컷은 보존한다.
D Opus high와 E Astra high는 연출 자료 없이 고정된 후보본만 독립 검수한다. D는 몰입과 밀도, E는 가림·색·동기화를 본다.
확장 조건은 실제 HyperFrames 출력으로 3초 24/30/60fps 합성 시험에서 투명·반투명·불투명 픽셀과 경계, 114개 PTS 및 길이, PCM 동일성과 초별 펄스 일치를 확인하고 25ms 지연과 알파 손실을 거부하는 것이다. 대체 합성 샘플은 엔진 검증으로 세지 않는다. 실사 대표 구간에서 누적 오차와 가림도 확인한다. 결과와 미검증 항목을 기록한다. B-2는 별도 승인 후 장면 단위 엔진 선택을 허용하며 시간표, 원음, 검수는 C의 기존 경로에 유지한다.
