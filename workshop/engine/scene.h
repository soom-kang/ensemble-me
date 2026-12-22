// look.h의 함수가 받는 값과 화면을 고칠 때 쓰는 도구.
#pragma once
#include "grade.h"
#include "mask.h"
#include "panels.h"

struct Scene {
    double t = 0;               // 곡 시각(초)
    int frame = 0;              // 59.94fps 기준 프레임 번호
    int shot = 0;               // 샷 번호
    double shotT = 0, shotDur = 0;   // 샷이 시작된 뒤 지난 시간, 샷 길이
    double progress = 0;        // 전환 진행. 전환이 아니면 0
    double scale = 1;           // 출력 높이 / 1080. 크기 값에 곱한다
    const Json* params = nullptr;    // 계획의 look.params
    const Json* plan = nullptr;      // 계획 전체
    const Json* shotPlan = nullptr;  // 현재 샷
    const Json* transition = nullptr;// 현재 전환
    Frame source;               // 보정하지 않은 원본 1920×1080
    const vector<Hit>* hits = nullptr;       // 합주에서 잰 타격
    const vector<Hit>* reactions = nullptr;  // 형식 2에서 현재 샷의 follow가 고른 사건. 옛 형식이면 없다
    std::function<Plane(const string&)> maskOf;

    // 이번 프레임까지의 타격이 만든 세기. decay는 초
    // 형식 2: who를 비우면 현재 샷의 follow를 따른다. all은 합주 타격이고, follow가 고르지 않은 사람은 0이다.
    //         follow의 mode가 sustain, phrase이면 [t, end) 동안 세기를 유지하고 manual이면 반응하지 않는다
    // 옛 형식: who가 비면 모든 악기
    double pulse(const string& who = "", double decay = .12) const {
        const bool mixed = !reactions || who == "all"; string mode = "hit";
        if (!mixed) {
            const Json& f = (*shotPlan)["follow"]; mode = f["mode"].str("hit");
            if (mode == "manual" || (!who.empty() && who != f["who"].str())) return 0;
        }
        const bool held = mode == "sustain" || mode == "phrase"; double v = 0;
        for (auto& h : mixed ? *hits : *reactions) {
            if (h.t > t + 1e-6) break;
            if (!reactions && !who.empty() && h.who != who) continue;
            if (held && h.end > h.t) { if (t + 1e-6 < h.end) v = max(v, h.strength); }
            else if (t - h.t < decay * 7) v = max(v, h.strength * exp((h.t - t) / decay));
        }
        return v;
    }
    // 소리 크기 0..1. all은 합주 전체이며 옛 형식에서는 악기 이름도 쓴다
    // 형식 2: who를 비우면 현재 샷의 follow를 따른다. 개인의 음량은 잴 수 없으므로 사람을 따르는 샷에서는 pulse와 같은 연출 곡선이다
    double energy(const string& who = "") const {
        if (reactions && who != "all") {
            const Json& f = (*shotPlan)["follow"];
            if (f.has("who") || !who.empty()) return pulse(who);
            if (f["mode"].str() == "manual") return 0;
        }
        const Json& e = (*plan)["energy"]; const Json& a = e[who.empty() ? "all" : who]; double z = t / max(1e-3, e["step"].num(.1)); int i = int(z);
        return a.size() ? a[min(i, a.size() - 1)].num() * (1 - (z - i)) + a[min(i + 1, a.size() - 1)].num() * (z - i) : 0;
    }
    // 화면 좌표의 인물 마스크 0..255. 계획의 cutout 구간에 이 연주자가 없으면 비어 있다
    Plane mask(const string& who) const { return maskOf ? maskOf(who) : Plane(); }
};

// 모든 픽셀을 RGB(0..255)로 고친다. f(x, y, r, g, b) — x, y는 1920×1080 기준 좌표
template <class F> void eachPixel(const Frame& d, F&& f) {
    double k = 1080. / d.h;
    bands(d.h / 2, [&](int y0, int y1) {
        for (int j = y0; j < y1; j++) for (int i = 0; i < d.w / 2; i++) {
            byte8 &pu = d.c[1].row(j)[i], &pv = d.c[2].row(j)[i]; float u = pu - 128.f, v = pv - 128.f, su = 0, sv = 0;
            for (int n = 0; n < 4; n++) {
                int x = 2 * i + (n & 1), y = 2 * j + (n >> 1); byte8& py = d.c[0].row(y)[x]; float l = 1.164384f * (py - 16.f);
                float r = clamp(l + 1.792741f * v, 0.f, 255.f), g = clamp(l - .213249f * u - .532909f * v, 0.f, 255.f), b = clamp(l + 2.112402f * u, 0.f, 255.f);
                f((x + .5) * k, (y + .5) * k, r, g, b);
                r = clamp(r, 0.f, 255.f); g = clamp(g, 0.f, 255.f); b = clamp(b, 0.f, 255.f);
                py = byte8(16.5f + .182586f * r + .614231f * g + .062007f * b);
                su += -.100644f * r - .338572f * g + .439216f * b; sv += .439216f * r - .398942f * g - .040274f * b;
            }
            pu = u8(128 + su / 4); pv = u8(128 + sv / 4);
        }
    }, 16);
}
// 기준 좌표의 밝기 0..1
inline float lumaAt(const Frame& d, double x, double y) {
    double k = d.h / 1080.; return (d.c[0].row(clamp(int(y * k), 0, d.h - 1))[clamp(int(x * k), 0, d.w - 1)] - 16) / 219.f;
}
