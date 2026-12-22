// 화면 전체를 고치는 효과 모음. 곡의 look.h에서 #include "looks.h"로 불러 쓰거나 복사해서 고친다.
// 크기와 좌표는 모두 1920×1080 기준이다. 세기 0이면 아무것도 바꾸지 않는다.
#pragma once
namespace looks {
inline float n01(int x, int y, int k = 0) { uint32_t h = uint32_t(x) * 374761393u + uint32_t(y) * 668265263u + uint32_t(k) * 2246822519u; h = (h ^ (h >> 13)) * 1274126177u; return (h ^ (h >> 16)) / 4294967295.f; }
inline Frame copy(const Frame& d) { Frame o(d.w, d.h); o.copyFrom(d); return o; }
struct RGB { float r, g, b; };
inline RGB rgb(const string& s) { int v = std::stoi(s.substr(1), nullptr, 16); return {float(v >> 16 & 255), float(v >> 8 & 255), float(v & 255)}; }

// 어두운 연습실 영상도 인쇄물처럼 밝게 읽히도록 밝기를 올린다
inline float lift(float l, float gamma = .6f) { return clamp(std::pow(max(0.f, l), gamma) * 1.08f - .02f, 0.f, 1.f); }
// 잔무늬를 뭉갠다. posterize와 halftone 앞에서 쓴다
inline void soften(Frame& d, double radius = 3) {
    int r = max(1, int(radius * d.h / 1080. + .5)); Plane &o = d.c[0], t(d.w, d.h);
    bands(d.h, [&](int y0, int y1) { for (int y = y0; y < y1; y++) { const byte8* a = o.row(y); byte8* q = t.row(y); int s = 0; for (int i = -r; i <= r; i++) s += a[clamp(i, 0, d.w - 1)]; for (int x = 0; x < d.w; x++) { q[x] = byte8(s / (2 * r + 1)); s += a[min(d.w - 1, x + r + 1)] - a[max(0, x - r)]; } } });
    bands(d.h, [&](int y0, int y1) { vector<int> s(d.w, 0); for (int i = -r; i <= r; i++) { const byte8* a = t.row(clamp(y0 + i, 0, d.h - 1)); for (int x = 0; x < d.w; x++) s[x] += a[x]; } for (int y = y0; y < y1; y++) { byte8* q = o.row(y); const byte8 *a = t.row(min(d.h - 1, y + r + 1)), *b = t.row(max(0, y - r)); for (int x = 0; x < d.w; x++) { q[x] = byte8(s[x] / (2 * r + 1)); s[x] += a[x] - b[x]; } } });
}

// 어두운 만화 외곽선. detail이 작을수록 잔선이 늘어난다. width는 선 굵기
inline void ink(Frame& d, float amount = 1, float detail = .10f, double width = 2.2, const Plane& only = {}) {
    if (amount <= 0) return; Frame s = copy(d); int k = max(1, int(width * d.h / 1080. + .5)); Color c = hex("#0b1026");
    bands(d.h, [&](int y0, int y1) { for (int y = y0; y < y1; y++) { const byte8 *a = s.c[0].row(max(0, y - k)), *m = s.c[0].row(y), *b = s.c[0].row(min(d.h - 1, y + k)); byte8* o = d.c[0].row(y); const byte8* z = only ? only.row(y) : nullptr;
        for (int x = 0; x < d.w; x++) { int l = max(0, x - k), r = min(d.w - 1, x + k); float gx = a[r] + 2 * m[r] + b[r] - a[l] - 2 * m[l] - b[l], gy = b[l] + 2 * b[x] + b[r] - a[l] - 2 * a[x] - a[r];
            float e = clamp((std::sqrt(gx * gx + gy * gy) / 876.f - detail) / (detail * .9f), 0.f, 1.f) * amount; if (z) e *= z[x] / 255.f; o[x] = byte8(o[x] + (c.y - o[x]) * e); } } });
}
// 색 단계를 줄인다. levels 3~6이 인쇄물처럼 보인다. 외곽선은 comic()처럼 원래 화면에서 먼저 구한다
inline void posterize(Frame& d, int levels = 5, float strength = 1, float saturate = 1.25f, float gamma = .75f) {
    if (strength <= 0) return; soften(d, 4 * strength);
    eachPixel(d, [=](double, double, float& r, float& g, float& b) { float l = .2126f * r + .7152f * g + .0722f * b, q = std::floor(lift(l / 255, gamma) * levels + .5f) / levels * 255, k = (q + 6) / (l + 6); auto f = [&](float v) { return v + (clamp(q + (v * k - q) * saturate, 0.f, 255.f) - v) * strength; }; r = f(r); g = f(g); b = f(b); });
}
// 단순한 면과 검은 선. 만화 한 칸처럼 보인다
inline void comic(Frame& d, int levels = 5, float lines = 1, float saturate = 1.3f, float detail = .12f) {
    Plane e(d.w, d.h, 0); { Frame s = copy(d); soften(s, 1.5); int k = max(1, int(2.4 * d.h / 1080. + .5));
        bands(d.h, [&](int y0, int y1) { for (int y = y0; y < y1; y++) { const byte8 *a = s.c[0].row(max(0, y - k)), *m = s.c[0].row(y), *b = s.c[0].row(min(d.h - 1, y + k)); byte8* o = e.row(y); for (int x = 0; x < d.w; x++) { int l = max(0, x - k), r = min(d.w - 1, x + k); float gx = a[r] + 2 * m[r] + b[r] - a[l] - 2 * m[l] - b[l], gy = b[l] + 2 * b[x] + b[r] - a[l] - 2 * a[x] - a[r]; o[x] = byte8(255 * clamp((std::sqrt(gx * gx + gy * gy) / (240.f + 3 * m[x]) - detail) / detail, 0.f, 1.f) * lines); } } }); }
    posterize(d, levels, 1, saturate); Color c = hex("#0b1026"); bands(d.h, [&](int y0, int y1) { for (int y = y0; y < y1; y++) for (int x = 0; x < d.w; x++) { byte8& o = d.c[0].row(y)[x]; o = byte8(o + (c.y - o) * e.row(y)[x] / 255.); } });
}
// 흑백 망점 인쇄. 어두운 곳일수록 점이 커진다. dark와 light는 잉크와 종이 색
inline void halftone(Frame& d, double cell = 9, double angle = 35, float strength = 1, const string& dark = "#0b1026", const string& light = "#fbeecb", float contrast = 1.3f, const Plane& only = {}, float gamma = .55f) {
    if (strength <= 0) return; Frame s = copy(d); soften(s, cell * .4); RGB a = rgb(dark), z = rgb(light); double c = cos(angle * kPi / 180), n = sin(angle * kPi / 180), k = d.h / 1080.; float soft = float(1.1 / (cell * k));
    eachPixel(d, [&, a, z](double x, double y, float& r, float& g, float& b) {
        float m = only ? only.row(min(d.h - 1, int(y * k)))[min(d.w - 1, int(x * k))] / 255.f * strength : strength; if (m <= 0) return;
        double u = (x * c + y * n) / cell, v = (-x * n + y * c) / cell, cu = std::floor(u) + .5, cv = std::floor(v) + .5, X = (cu * c - cv * n) * cell, Y = (cu * n + cv * c) * cell;
        float l = clamp((lift(lumaAt(s, X, Y), gamma) - .5f) * contrast + .5f, 0.f, 1.f), dist = float(hypot(u - cu, v - cv)), rad = .74f * std::sqrt(1 - l), e = clamp((rad - dist) / soft + .5f, 0.f, 1.f);
        r += (z.r + (a.r - z.r) * e - r) * m; g += (z.g + (a.g - z.g) * e - g) * m; b += (z.b + (a.b - z.b) * e - b) * m; });
}
// 원래 색을 살린 채 중간 밝기에 색점을 얹는다. 옛 만화의 살색·하늘색 점
inline void bendayTint(Frame& d, double cell = 11, const string& color = "#ee4035", float strength = .7f, float low = .45f, float high = .95f, double angle = 20) {
    if (strength <= 0) return; Frame s = copy(d); soften(s, cell * .4); RGB q = rgb(color); double c = cos(angle * kPi / 180), n = sin(angle * kPi / 180), k = d.h / 1080.; float soft = float(1.1 / (cell * k));
    eachPixel(d, [&, q](double x, double y, float& r, float& g, float& b) { double u = (x * c + y * n) / cell, v = (-x * n + y * c) / cell, cu = std::floor(u) + .5, cv = std::floor(v) + .5; float l = lift(lumaAt(s, (cu * c - cv * n) * cell, (cu * n + cv * c) * cell)), w = clamp(1 - std::abs(l - (low + high) / 2) / ((high - low) / 2), 0.f, 1.f), e = clamp((.52f * std::sqrt(w) - float(hypot(u - cu, v - cv))) / soft + .5f, 0.f, 1.f) * strength;
        r += (r * q.r / 255 * 1.15f - r) * e; g += (g * q.g / 255 * 1.15f - g) * e; b += (b * q.b / 255 * 1.15f - b) * e; });
}
// 인쇄가 어긋난 듯 색만 민다
inline void misprint(Frame& d, double dx = 6, double dy = 3) {
    int x = int(std::lround(dx * d.h / 2160.)), y = int(std::lround(dy * d.h / 2160.)); if (!x && !y) return; Frame s = copy(d);
    for (int c = 1; c < 3; c++) { int q = c == 1 ? 1 : -1; Plane &o = d.c[c], &a = s.c[c]; for (int j = 0; j < o.h; j++) { const byte8* z = a.row(clamp(j - q * y, 0, o.h - 1)); byte8* p = o.row(j); for (int i = 0; i < o.w; i++) p[i] = z[clamp(i - q * x, 0, o.w - 1)]; } }
}
// 한 방향으로 번진다. 빠른 이동이나 전환에 쓴다. dx, dy는 번지는 길이
inline void smear(Frame& d, double dx, double dy) {
    double len = hypot(dx, dy); if (len < 2) return; Frame s = copy(d);
    for (int c = 0; c < 3; c++) { Plane &o = d.c[c], &a = s.c[c]; double k = o.h / 1080.; int n = clamp(int(len * k / 2), 3, 64);
        bands(o.h, [&](int y0, int y1) { vector<int> sum(o.w); for (int y = y0; y < y1; y++) { std::fill(sum.begin(), sum.end(), 0); for (int i = 0; i < n; i++) { double u = double(i) / (n - 1) - .5; int X = int(std::lround(dx * k * u)); const byte8* z = a.row(clamp(int(y + dy * k * u), 0, o.h - 1)); for (int x = 0; x < o.w; x++) sum[x] += z[clamp(x + X, 0, o.w - 1)]; } byte8* p = o.row(y); for (int x = 0; x < o.w; x++) p[x] = byte8(sum[x] / n); } }); }
}
// 한 점에서 바깥으로 번진다
inline void zoomBlur(Frame& d, double cx, double cy, double amount) {
    if (amount < .004) return; Frame s = copy(d);
    for (int c = 0; c < 3; c++) { Plane &o = d.c[c], &a = s.c[c]; double k = o.h / 1080., X = cx * k, Y = cy * k; const int n = 18;
        bands(o.h, [&](int y0, int y1) { for (int y = y0; y < y1; y++) { byte8* p = o.row(y); for (int x = 0; x < o.w; x++) { int v = 0; double jit = n01(x, y, c); for (int i = 0; i < n; i++) { double z = 1 - amount * (i + jit) / n; v += a.row(clamp(int(Y + (y - Y) * z), 0, o.h - 1))[clamp(int(X + (x - X) * z), 0, o.w - 1)]; } p[x] = byte8(v / n); } } }); }
}
inline void flash(Frame& d, const string& color, float amount) { if (amount <= 0) return; RGB q = rgb(color); eachPixel(d, [=](double, double, float& r, float& g, float& b) { r += (q.r - r) * amount; g += (q.g - g) * amount; b += (q.b - b) * amount; }); }
// 인물만 남기고 배경을 고친다. f(x, y, r, g, b). 마스크가 없으면 아무것도 하지 않는다
template <class F> void background(Frame& d, const Plane& who, F&& f) {
    if (!who) return; double k = d.h / 1080.;
    eachPixel(d, [&](double x, double y, float& r, float& g, float& b) { float m = 1 - who.row(min(d.h - 1, int(y * k)))[min(d.w - 1, int(x * k))] / 255.f; if (m <= 0) return; float R = r, G = g, B = b; f(x, y, R, G, B); r += (R - r) * m; g += (G - g) * m; b += (B - b) * m; });
}
// 오려 붙인 종이 인형처럼 인물 둘레에 테두리를 두른다
inline void sticker(Frame& d, const Plane& who, double width = 14, const string& color = "#fbeecb", const string& shade = "#0b1026", double drop = 10) {
    if (!who) return; int r = max(1, int(width * d.h / 1080.)); double k = d.h / 1080.; Plane a(d.w, d.h), b(d.w, d.h);
    bands(d.h, [&](int y0, int y1) { for (int y = y0; y < y1; y++) { const byte8* z = who.row(y); byte8* o = a.row(y); for (int x = 0; x < d.w; x++) { int v = 0; for (int i = -r; i <= r; i += max(1, r / 6)) v = max(v, int(z[clamp(x + i, 0, d.w - 1)])); o[x] = byte8(v); } } });
    bands(d.h, [&](int y0, int y1) { for (int y = y0; y < y1; y++) { byte8* o = b.row(y); for (int x = 0; x < d.w; x++) { int v = 0; for (int i = -r; i <= r; i += max(1, r / 6)) v = max(v, int(a.row(clamp(y + i, 0, d.h - 1))[x])); o[x] = byte8(v); } } });
    RGB c = rgb(color), s = rgb(shade); int dp = int(drop * k);
    eachPixel(d, [&](double X, double Y, float& R, float& G, float& B) { int x = min(d.w - 1, int(X * k)), y = min(d.h - 1, int(Y * k)); float m = who.row(y)[x] / 255.f, e = b.row(y)[x] / 255.f, sh = b.row(max(0, y - dp))[max(0, x - dp)] / 255.f;
        auto mix = [&](float v, float p, float q) { float bg = v + (q - v) * sh * .75f * (1 - e); return v + (bg + (p - bg) * e - v) * (1 - m); }; R = mix(R, c.r, s.r); G = mix(G, c.g, s.g); B = mix(B, c.b, s.b); });
}
// 타격에 카메라가 튄다. camera()에서 부른다
inline void jolt(Box& b, double amount, int frame) { if (amount <= 0) return; b.x += (n01(frame, 1) - .5) * 60 * amount; b.y += (n01(frame, 2) - .5) * 60 * amount; b.rot += (n01(frame, 3) - .5) * 5 * amount; }
}
