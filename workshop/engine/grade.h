// 색. rev.3의 Blue Jazz 색 표를 옮기고 강도와 색을 바꿀 수 있게 했다.
#pragma once
#include "plan.h"
#include <mutex>

struct Tone { byte8 lum[256]; uint16_t uv[64][65536]; };
// 색 표 하나를 채운다. y,u,v는 0..255. 밝기는 y로만 정하고 색은 세 값으로 정한다.
using ToneFn = std::function<Color(double y, double u, double v)>;
inline std::shared_ptr<Tone> makeTone(const ToneFn& f) {
    auto t = std::make_shared<Tone>();
    for (int y = 0; y < 256; y++) t->lum[y] = u8(clamp(f(y, 128, 128).y, 16., 240.));
    parallel(64, [&](int j) {
        for (int u = 0; u < 256; u++) for (int v = 0; v < 256; v++) {
            Color c = f(4 * j + 1.5, u, v);
            t->uv[j][256 * u + v] = uint16_t(clamp(int(lround(c.v)), 16, 240) << 8 | clamp(int(lround(c.u)), 16, 240));
        }
    });
    return t;
}
inline Color blueJazz(double y, double u, double v, bool skinSide) {
    double t = clamp((y - 16) / 219, 0., 1.);
    double lum = 25 + 195 * pow(t, 1.23) - 9 * sin(t * 6.283) * sin(t * 3.14159) + 5 * smooth((t - .72) / .28);
    double warmth = smooth((v - 131) / 16) * smooth((132 - u) / 17) * smooth((t - .08) / .24), sky = smooth((u - 122) / 15) * (1 - warmth);
    double light = smooth((t - .46) / .44), cool = (1 - .97 * warmth) * (1 - light * .94);
    double blue = (16 + 8 * sin(3.14159 * clamp(t * 1.6, 0., 1.))) * cool, sat = .86 + .22 * warmth + .10 * sky;
    double U = (u - 128) * sat + blue - 8 * light - 3 * warmth, V = (v - 128) * sat - (12 + 4 * sky) * cool + 6 * light + 3 * warmth;
    if (skinSide) { double skin = smooth((v - 126) / 11) * smooth((139 - u) / 13) * smooth((t - .14) / .24) * (1 - smooth((t - .7) / .24)); V += 6 * skin; U -= 7 * skin; }
    return {lum, U + 128, V + 128};
}
// 두 색 인쇄. dark에서 light로 이어지며 levels가 있으면 단계로 끊는다. keep은 남길 원래 색의 비율.
inline Color duotone(double y, double u, double v, Color dark, Color light, double levels, double keep, double contrast) {
    double t = clamp((y - 16) / 219, 0., 1.); t = clamp((t - .5) * contrast + .5, 0., 1.);
    if (levels > 1) t = clamp(floor(t * levels) / (levels - 1), 0., 1.);
    return {dark.y + (light.y - dark.y) * t, dark.u + (light.u - dark.u) * t + (u - 128) * keep, dark.v + (light.v - dark.v) * t + (v - 128) * keep};
}
using CustomTone = std::function<bool(const string&, const Json&, ToneFn&)>;
// 이름: blue(기본), blue-skin(드럼 쪽 피부색 보정), duo(dark, light, levels, keep, contrast), none, 또는 look.h에서 만든 이름
inline std::shared_ptr<Tone> toneFor(const Json& g, const CustomTone& custom) {
    static std::map<string, std::shared_ptr<Tone>> made;
    string name = g["name"].str("blue"), key = name;
    if (name == "none") return nullptr;
    for (int i = 0; i < g.size(); i++) if (g.k[i] != "strength" && g.k[i] != "grain" && g.k[i] != "vignette") key += "|" + g.k[i] + "=" + g.a[i].s + std::to_string(g.a[i].n);
    auto& slot = made[key]; if (slot) return slot;
    ToneFn f;
    if (custom && custom(name, g, f)) return slot = makeTone(f);
    if (name == "duo") {
        Color d = hex(g["dark"].str("#0b1b45")), l = hex(g["light"].str("#f7e6bd")); double n = g["levels"].num(), k = g["keep"].num(), c = g["contrast"].num(1.15);
        return slot = makeTone([=](double y, double u, double v) { return duotone(y, u, v, d, l, n, k, c); });
    }
    require(name == "blue" || name == "blue-skin", "모르는 색 이름: " + name);
    bool skin = name == "blue-skin";
    return slot = makeTone([=](double y, double u, double v) { return blueJazz(y, u, v, skin); });
}
inline void applyTone(const Frame& d, const Tone& t, double s) {
    s = clamp(s, 0., 1.); if (s <= 0) return; int k = int(lround(s * 256));
    byte8 lum[256]; for (int i = 0; i < 256; i++) lum[i] = byte8((i * (256 - k) + t.lum[i] * k + 128) >> 8);
    bands(d.h / 2, [&](int y0, int y1) {
        for (int y = y0; y < y1; y++) {
            byte8 *a = d.c[0].row(2 * y), *b = d.c[0].row(2 * y + 1), *u = d.c[1].row(y), *v = d.c[2].row(y);
            for (int x = 0; x < d.w / 2; x++) {
                int m = (a[2 * x] + b[2 * x] + a[2 * x + 1] + b[2 * x + 1]) >> 4; uint16_t c = t.uv[m][256 * u[x] + v[x]];
                u[x] = byte8((u[x] * (256 - k) + (c & 255) * k + 128) >> 8); v[x] = byte8((v[x] * (256 - k) + (c >> 8) * k + 128) >> 8);
            }
            for (byte8* l : {a, b}) for (int x = 0; x < d.w; x++) l[x] = lum[l[x]];
        }
    }, 24);
}
// 필름 입자와 가장자리 어둡기. 무늬는 1920×1080 기준 좌표에서 고른다.
inline void film(const Frame& d, int frame, double grain, double vignette) {
    if (grain <= 0 && vignette <= 0) return;
    struct Dust { int8_t v[512][512]; Dust() { uint32_t a = 0xbeebcafe; auto r = [&] { a ^= a << 13; a ^= a >> 17; a ^= a << 5; return int(a & 255); }; for (auto& q : v) { for (int x = 0; x < 512; x++) q[x] = int8_t(lround((r() + r() + r() - 382.5) / 16.5)); for (int x = 0; x < 16; x++) r(), r(), r(); } } };
    static const Dust dust; static vector<float> ex, ey; static vector<int> gx; static int w = 0;
    if (w != d.w) {
        w = d.w; ex.resize(d.w); ey.resize(d.h); gx.resize(d.w);
        for (int x = 0; x < d.w; x++) { double z = ((x + .5) * 1920 / d.w - 960) / 960; ex[x] = z * z; gx[x] = int((x + .5) * 1920 / d.w); }
        for (int y = 0; y < d.h; y++) { double z = ((y + .5) * 1080 / d.h - 540) / 540; ey[y] = z * z; }
    }
    int step = frame * 2 / 5, sx = step * 83, sy = step * 53; float g = float(grain) / 4, k = float(vignette) * 4.6f, top = 14 * float(vignette), lift = vignette > 0 ? 1 : 0;
    bands(d.h, [&](int y0, int y1) {
        for (int y = y0; y < y1; y++) {
            byte8* o = d.c[0].row(y); const int8_t* n = dust.v[(int((y + .5) * 1080 / d.h) + sy) & 511];
            for (int x = 0; x < d.w; x++) { float r = ex[x] + ey[y]; o[x] = byte8(clamp(o[x] + lift - min(top, r * r * k) + n[(gx[x] + sx) & 511] * g + .5f, 16.f, 235.f)); }
        }
    });
}
