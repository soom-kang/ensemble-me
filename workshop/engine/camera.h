// 고정 카메라 원본에서 구도를 잘라 확대, 이동, 회전한다.
#pragma once
#include "plan.h"
#include <arm_neon.h>

struct Box { double x = 0, y = 0, w = kSourceW, h = kSourceH, rot = 0; };

inline Box readBox(const Json& j) {
    const Json& b = j["box"]; Box r;
    if (b.size() >= 4) r = {b[0].num(), b[1].num(), b[2].num(), b[3].num(), 0};
    r.rot = j["rot"].num();
    require(r.w > 0 && r.h > 0, "box의 너비와 높이는 0보다 커야 한다");
    return r;
}
// 시각 사이의 구도를 잇는다. ease는 그 시각에 도착하는 움직임이다.
inline Box viewAt(const Json& keys, double t) {
    if (!keys.size()) return {};
    if (t <= keys[0]["t"].num()) return readBox(keys[0]);
    for (int i = 1; i < keys.size(); i++) {
        double a = keys[i - 1]["t"].num(), b = keys[i]["t"].num();
        if (t >= b) continue;
        Box p = readBox(keys[i - 1]), q = readBox(keys[i]);
        double m = ease(keys[i]["ease"].str("inOut"), (t - a) / max(1e-9, b - a));
        return {p.x + (q.x - p.x) * m, p.y + (q.y - p.y) * m, p.w + (q.w - p.w) * m, p.h + (q.h - p.h) * m, p.rot + (q.rot - p.rot) * m};
    }
    return readBox(keys[keys.size() - 1]);
}
// 화면 비율에 맞게 가운데를 기준으로 자르고, 원본 밖으로 나가지 않게 옮긴다.
inline Box cover(Box b, double aspect) {
    double cx = b.x + b.w / 2, cy = b.y + b.h / 2;
    if (b.w / b.h > aspect) b.w = b.h * aspect; else b.h = b.w / aspect;
    if (b.w > kSourceW) { b.h *= kSourceW / b.w; b.w = kSourceW; }
    if (b.h > kSourceH) { b.w *= kSourceH / b.h; b.h = kSourceH; }
    b.x = clamp(cx - b.w / 2, 0., kSourceW - b.w); b.y = clamp(cy - b.h / 2, 0., kSourceH - b.h);
    return b;
}

// 출력 픽셀마다 원본의 어느 픽셀을 얼마나 섞을지 정한다. 축소할 때는 범위를 넓혀 계단을 막는다.
struct Taps { int n = 4; vector<int> at; vector<float> w; };
inline Taps taps(double start, double span, int full, int off, int count, int limit) {
    double r = span / full, k = max(1., r), sup = 2 * k;
    int raw = int(ceil(2 * sup)) + (r > 1 ? 1 : 0);
    Taps t; t.n = min((raw + 3) & ~3, limit); t.at.resize(count); t.w.assign(size_t(count) * t.n, 0);
    for (int i = 0; i < count; i++) {
        double z = start + (off + i + .5) * r - .5;
        int first = int(floor(z - sup)) + 1, lo = clamp(first, 0, limit - t.n);
        float* w = &t.w[size_t(i) * t.n]; double sum = 0;
        for (int j = 0; j < raw; j++) {
            double d = fabs((first + j - z) / k), v = d < 1 ? 1.5 * d * d * d - 2.5 * d * d + 1 : d < 2 ? -.5 * d * d * d + 2.5 * d * d - 4 * d + 2 : 0;
            w[clamp(first + j, 0, limit - 1) - lo < t.n ? clamp(first + j, 0, limit - 1) - lo : t.n - 1] += v; sum += v;
        }
        for (int j = 0; j < t.n; j++) w[j] /= sum;
        t.at[i] = lo;
    }
    return t;
}
inline void across(const byte8* s, const Taps& t, float* out) {
    int count = int(t.at.size());
    for (int i = 0; i < count; i++) {
        const byte8* p = s + t.at[i]; const float* w = &t.w[size_t(i) * t.n];
        float32x4_t acc = vdupq_n_f32(0);
        for (int j = 0; j + 4 <= t.n; j += 4) {
            uint32_t four; memcpy(&four, p + j, 4);
            uint16x8_t wide = vmovl_u8(vcreate_u8(four));
            acc = vfmaq_f32(acc, vcvtq_f32_u32(vmovl_u16(vget_low_u16(wide))), vld1q_f32(w + j));
        }
        out[i] = vaddvq_f32(acc);
    }
}
// b는 평면 좌표. 전체 크기 fw×fh 중 (ox, oy)부터 d 크기만큼 그린다.
inline void resample(const Plane& s, Box b, int fw, int fh, int ox, int oy, const Plane& d) {
    if (fabs(b.w - fw) < 1e-6 && fabs(b.h - fh) < 1e-6 && fabs(b.x - round(b.x)) < 1e-6 && fabs(b.y - round(b.y)) < 1e-6) {
        int x = int(round(b.x)) + ox, y = int(round(b.y)) + oy;
        if (x >= 0 && y >= 0 && x + d.w <= s.w && y + d.h <= s.h) { d.copyFrom(s.part(x, y, d.w, d.h)); return; }
    }
    Taps H = taps(b.x, b.w, fw, ox, d.w, s.w), V = taps(b.y, b.h, fh, oy, d.h, s.h);
    bands(d.h, [&](int y0, int y1) {
        int lo = V.at[y0], hi = V.at[y1 - 1] + V.n;
        vector<float> rows(size_t(hi - lo) * d.w), acc(d.w);
        for (int r = lo; r < hi; r++) across(s.row(r), H, &rows[size_t(r - lo) * d.w]);
        for (int y = y0; y < y1; y++) {
            std::fill(acc.begin(), acc.end(), .5f);
            const float* w = &V.w[size_t(y) * V.n]; float* q = acc.data();
            for (int j = 0; j < V.n; j++) {
                if (!w[j]) continue;
                const float* r = &rows[size_t(V.at[y] + j - lo) * d.w]; float k = w[j];
                for (int x = 0; x < d.w; x++) q[x] += r[x] * k;
            }
            byte8* o = d.row(y);
            for (int x = 0; x < d.w; x++) o[x] = byte8(min(255.f, max(0.f, q[x])));
        }
    }, 40);
}
inline float bicubic(const Plane& s, double x, double y) {
    int ix = int(floor(x)), iy = int(floor(y)); float u = x - ix, v = y - iy;
    auto k = [](float t, float* w) { float a = t * t, b = a * t; w[0] = -.5f * t + a - .5f * b; w[1] = 1 - 2.5f * a + 1.5f * b; w[2] = .5f * t + 2 * a - 1.5f * b; w[3] = -.5f * a + .5f * b; };
    float a[4], b[4], sum = 0; k(u, a); k(v, b);
    for (int j = 0; j < 4; j++) {
        const byte8* r = s.row(clamp(iy - 1 + j, 0, s.h - 1)); float line = 0;
        for (int i = 0; i < 4; i++) line += a[i] * r[clamp(ix - 1 + i, 0, s.w - 1)];
        sum += b[j] * line;
    }
    return sum;
}
inline void turned(const Plane& s, Box b, int fw, int fh, int ox, int oy, const Plane& d) {
    double a = b.rot * kPi / 180, c = cos(a), n = sin(a), r = b.w / fw, cx = b.x + b.w / 2, cy = b.y + b.h / 2;
    Plane src = s; double sx = 0, sy = 0, k = 1;
    if (r > 1.15) { // 먼저 출력 배율로 줄인 뒤 돌린다
        double hw = (fabs(b.w * c) + fabs(b.h * n)) / 2 + 4 * r, hh = (fabs(b.w * n) + fabs(b.h * c)) / 2 + 4 * r;
        double x0 = max(0., cx - hw), y0 = max(0., cy - hh), x1 = min(double(s.w), cx + hw), y1 = min(double(s.h), cy + hh);
        int w = max(8, int((x1 - x0) / r)), h = max(8, int((y1 - y0) / r));
        src = Plane(w, h); resample(s, {x0, y0, x1 - x0, y1 - y0}, w, h, 0, 0, src);
        sx = x0; sy = y0; k = (x1 - x0) / w;
    }
    bands(d.h, [&](int y0, int y1) {
        for (int y = y0; y < y1; y++) for (int x = 0; x < d.w; x++) {
            double u = (ox + x + .5 - fw / 2.) * r, v = (oy + y + .5 - fh / 2.) * r;
            d.row(y)[x] = u8(bicubic(src, (cx + u * c - v * n - sx) / k - .5, (cy + u * n + v * c - sy) / k - .5));
        }
    }, 24);
}
inline void shoot(const Plane& s, Box b, int sub, int fw, int fh, int ox, int oy, const Plane& d) {
    double f = double(kSourceW) / s.w; (void)sub;
    b.x /= f; b.y /= f; b.w /= f; b.h /= f;
    if (fabs(b.rot) > 1e-3) turned(s, b, fw, fh, ox, oy, d); else resample(s, b, fw, fh, ox, oy, d);
}
// 화면 칸의 전체 크기 fw×fh에 구도를 맞추고 보이는 부분만 그린다. 크기와 위치는 짝수여야 한다.
inline void shoot(const Frame& s, Box b, int fw, int fh, int ox, int oy, const Frame& d) {
    b = cover(b, double(fw) / fh);
    parallel(3, [&](int i) { int f = i ? 2 : 1; shoot(s.c[i], b, f, fw / f, fh / f, ox / f, oy / f, d.c[i]); });
}
