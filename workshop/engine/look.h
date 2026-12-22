// 영화별 효과가 연결되는 자리. 곡 폴더에 look.h를 두면 이 파일 대신 컴파일한다.
// 필요한 함수만 고치고 나머지는 그대로 둔다. 쓸 수 있는 값은 scene.h를 본다.
#pragma once

// 구도를 정한 뒤, 화면을 자르기 전. b를 고치면 카메라가 움직인다. panel은 칸 번호(칸이 없으면 -1)
inline void camera(Box& b, int panel, const Scene& s) {}
// 새 색 이름을 만들 때. 처리했으면 true
inline bool tone(const string& name, const Json& grade, ToneFn& f) { return false; }
// 색 보정 뒤, 입자와 그래픽 앞
inline void beforeGraphics(Frame& canvas, const Scene& s) {}
// 그래픽까지 합친 뒤
inline void afterGraphics(Frame& canvas, const Scene& s) {}
// 전환. s.progress는 0..1, canvas에는 to가 들어 있다. 처리했으면 true, 아니면 엔진의 전환을 쓴다
inline bool transition(Frame& canvas, const Frame& from, const Frame& to, const Scene& s) { return false; }
