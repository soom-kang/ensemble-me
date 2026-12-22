// 개수 제한이 없는 다각형 화면 칸과 화면 전환의 가림판.
#pragma once
#include "camera.h"

using Points = vector<std::pair<double, double>>;
inline Points readPoints(const Json& j) { Points p; for (auto& q : j) p.push_back({q[0].num(), q[1].num()}); return p; }
// shape는 점 목록 하나 또는 시각별 모양이다. 점 개수가 같으면 이어서 변형하고, 다르면 다음 시각에 바뀐다.
inline Points shapeAt(const Json& s, double t) {
    if (!s.size()) return {{0, 0}, {1920, 0}, {1920, 1080}, {0, 1080}};
    if (s[0].kind == Json::Array) return readPoints(s);
    if (t <= s[0]["t"].num()) return readPoints(s[0]["points"]);
    for (int i = 1; i < s.size(); i++) {
        double a = s[i - 1]["t"].num(), b = s[i]["t"].num();
        if (t >= b) continue;
        Points p = readPoints(s[i - 1]["points"]), q = readPoints(s[i]["points"]);
        if (p.size() != q.size()) return p;
        double m = ease(s[i]["ease"].str("inOut"), (t - a) / max(1e-9, b - a));
        for (size_t n = 0; n < p.size(); n++) { p[n].first += (q[n].first - p[n].first) * m; p[n].second += (q[n].second - p[n].second) * m; }
        return p;
    }
    return readPoints(s[s.size() - 1]["points"]);
}
inline double hash2(int x, int y, int seed = 0) {
    uint32_t h = uint32_t(x) * 374761393u + uint32_t(y) * 668265263u + uint32_t(seed) * 2246822519u;
    h = (h ^ h >> 13) * 1274126177u; return ((h ^ h >> 16) & 0xffffff) / double(0xffffff);
}
// 1920×1080 기준 좌표의 부드러운 무늬. 해상도가 달라도 같은 자리에 나온다. 결과는 -1..1
inline double noise(double x, double y, int seed = 0) {
    int i = int(floor(x)), j = int(floor(y)); double u = smooth(x - i), v = smooth(y - j);
    double a = hash2(i, j, seed), b = hash2(i + 1, j, seed), c = hash2(i, j + 1, seed), d = hash2(i + 1, j + 1, seed);
    return 2 * (a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v) - 1;
}

struct Cut {                    // 화면에서 칸이 차지하는 부분
    int fx = 0, fy = 0, fw = 2, fh = 2;   // 칸 전체의 위치와 크기(화면 밖 포함)
    int x = 0, y = 0, w = 0, h = 0;       // 화면에 보이는 부분
    Plane fill, edge;           // 0..255 덮는 정도
    bool whole = false;         // 화면 전체를 테두리 없이 덮음
};
inline Cut cutShape(const Points& p, double border, double rough, int seed, int W, int H) {
    double k = H / 1080., x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    vector<std::pair<double, double>> q;
    for (auto [x, y] : p) { q.push_back({x * k, y * k}); x0 = min(x0, x * k); x1 = max(x1, x * k); y0 = min(y0, y * k); y1 = max(y1, y * k); }
    Cut c; double pad = border * k / 2 + rough * k + 2;
    auto even = [](double v) { return int(floor(v / 2)) * 2; };
    c.fx = even(x0); c.fy = even(y0); c.fw = max(2, even(x1 - c.fx + 1.99)); c.fh = max(2, even(y1 - c.fy + 1.99));
    int a = max(0, even(x0 - pad)), b = max(0, even(y0 - pad)); int r = min(W, even(x1 + pad + 2)), s = min(H, even(y1 + pad + 2));
    if (p.size() < 3 || r <= a || s <= b) return c;
    c.x = a; c.y = b; c.w = r - a; c.h = s - b;
    if (border <= 0 && rough <= 0 && q.size() == 4 && x0 <= 0 && y0 <= 0 && x1 >= W && y1 >= H) {
        bool rect = true; for (auto [x, y] : q) rect &= (x <= 0 || x >= W) && (y <= 0 || y >= H);
        if (rect) { c.whole = true; return c; }
    }
    c.fill = Plane(c.w, c.h); c.edge = Plane(c.w, c.h, 0);
    double half = border * k / 2; int n = int(q.size());
    bands(c.h, [&](int r0, int r1) {
        for (int j = r0; j < r1; j++) for (int i = 0; i < c.w; i++) {
            double x = c.x + i + .5, y = c.y + j + .5, best = 1e18; bool in = false;
            for (int m = 0, o = n - 1; m < n; o = m++) {
                double ax = q[o].first, ay = q[o].second, bx = q[m].first - ax, by = q[m].second - ay, px = x - ax, py = y - ay;
                double u = clamp((px * bx + py * by) / max(1e-9, bx * bx + by * by), 0., 1.), dx = px - u * bx, dy = py - u * by;
                best = min(best, dx * dx + dy * dy);
                if ((q[m].second > y) != (ay > y) && x < bx * (y - ay) / by + ax) in = !in;
            }
            double d = sqrt(best) * (in ? 1 : -1);
            if (rough > 0 && fabs(d) < half + rough * k * 2 + 2) d += rough * k * (.7 * noise(x / k / 46, y / k / 46, seed) + .3 * noise(x / k / 11, y / k / 11, seed + 1));
            c.fill.row(j)[i] = u8(255 * unit(d + .5));
            if (half > 0) c.edge.row(j)[i] = u8(255 * unit(half - fabs(d) + .5));
        }
    }, 16);
    return c;
}
// 가림판(0..255)만큼 a 위에 b를 섞는다.
inline void blend(const Plane& a, const Plane& b, const Plane& m, bool half) {
    bands(a.h, [&](int y0, int y1) {
        for (int y = y0; y < y1; y++) {
            byte8 *o = a.row(y); const byte8* s = b.row(y);
            if (!half) { const byte8* k = m.row(y); for (int x = 0; x < a.w; x++) { int v = o[x] * (255 - k[x]) + s[x] * k[x] + 127; o[x] = byte8((v + 1 + (v >> 8)) >> 8); } }
            else { const byte8 *k = m.row(2 * y), *l = m.row(2 * y + 1); for (int x = 0; x < a.w; x++) { int q = (k[2 * x] + k[2 * x + 1] + l[2 * x] + l[2 * x + 1] + 2) >> 2, v = o[x] * (255 - q) + s[x] * q + 127; o[x] = byte8((v + 1 + (v >> 8)) >> 8); } }
        }
    });
}
inline void blend(const Frame& a, const Frame& b, const Plane& m) { for (int i = 0; i < 3; i++) blend(a.c[i], b.c[i], m, i > 0); }
inline void tint(const Frame& a, Color k, const Plane& m) {
    int v[3] = {int(lround(k.y)), int(lround(k.u)), int(lround(k.v))};
    for (int i = 0; i < 3; i++) bands(a.c[i].h, [&](int y0, int y1) {
        for (int y = y0; y < y1; y++) for (int x = 0; x < a.c[i].w; x++) {
            int q = i ? (m.row(2 * y)[2 * x] + m.row(2 * y)[2 * x + 1] + m.row(2 * y + 1)[2 * x] + m.row(2 * y + 1)[2 * x + 1] + 2) >> 2 : m.row(y)[x];
            if (q) { byte8& o = a.c[i].row(y)[x]; o = byte8((o * (255 - q) + v[i] * q + 127) / 255); }
        }
    });
}
// 엔진에 들어 있는 전환. look.h가 처리하지 않았을 때만 쓴다. canvas에는 새 화면이 들어 있다.
inline bool builtinTransition(const Frame& canvas, const Frame& from, const Json& j, double p) {
    string kind = j["kind"].str("cut");
    int W = canvas.w, H = canvas.h; double k = H / 1080.;
    p = ease(j["ease"].str("inOut"), p);
    if (kind == "slide") {
        double a = j["angle"].num(0) * kPi / 180; bool side = fabs(cos(a)) >= fabs(sin(a)); int sign = (side ? cos(a) : sin(a)) >= 0 ? 1 : -1;
        Frame to(W, H); to.copyFrom(canvas); int move = int(lround((side ? W : H) * p / 2)) * 2 * sign;
        for (int i = 0; i < 3; i++) {
            int f = i ? 2 : 1, w = W / f, h = H / f, m = move / f;
            for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
                int sx = side ? x + m : x, sy = side ? y : y + m; bool old = sx >= 0 && sx < w && sy >= 0 && sy < h;
                if (!old) { if (side) sx -= sign * w; else sy -= sign * h; }
                canvas.c[i].row(y)[x] = (old ? from : to).c[i].row(sy)[sx];
            }
        }
        return true;
    }
    bool tear = kind == "tear", wipe = kind == "wipe" || tear, iris = kind == "iris", mix = kind == "dissolve";
    if (!wipe && !iris && !mix) return false;
    double a = j["angle"].num(tear ? 14 : 0) * kPi / 180, c = cos(a), s = sin(a), reach = (fabs(c) * W + fabs(s) * H) / 2 + 60 * k;
    double cx = j["center"].size() ? j["center"][0].num() * k : W / 2., cy = j["center"].size() ? j["center"][1].num() * k : H / 2.;
    double far = hypot(max(cx, W - cx), max(cy, H - cy)) + 4, paper = j["edge"].num(tear ? 26 : 0) * k;
    Plane old(W, H), rim(W, H, 0);
    bands(H, [&](int y0, int y1) {
        for (int y = y0; y < y1; y++) for (int x = 0; x < W; x++) {
            if (mix) { old.row(y)[x] = u8(255 * (1 - p)); continue; }
            double d = iris ? hypot(x + .5 - cx, y + .5 - cy) - far * p : (x + .5 - W / 2.) * c + (y + .5 - H / 2.) * s + reach - 2 * reach * p;
            double rag = tear ? k * (20 * noise(x / k / 70, y / k / 70, 5) + 9 * noise(x / k / 13, y / k / 13, 6)) : 0;
            old.row(y)[x] = u8(255 * unit(d + rag + .5));
            if (paper > 0) rim.row(y)[x] = u8(255 * unit(min(d + rag, paper + (tear ? k * 8 * noise(x / k / 9, y / k / 9, 7) : 0) - d - rag) + .5));
        }
    });
    blend(canvas, from, old);
    if (paper > 0) tint(canvas, hex(j["color"].str("#f6ecd4")), rim);
    return true;
}
