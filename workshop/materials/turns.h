// 두 장면의 경계가 모양을 그리며 번지는 전환. 곡의 look.h에서 #include "turns.h"로 부르고 transition()에서 turn()을 돌려준다.
// 계획: "transition": {"dur": .32, "kind": "fan", "center": [960, 540], "blades": 8, "color": "#fff2cf"}
#pragma once
namespace turns {
// fan     회전 날개. blades 날개 수, twist 휘는 정도(음수면 반대로 휜다), spin 1이나 -1로 도는 방향
// ripple  가운데에서 퍼지는 물결. waves 물결 수, depth 물결 깊이(0~.6), twist 바깥으로 갈수록 밀리는 정도, spin 번지며 도는 정도
// 공통    center, color와 edge(경계선 색과 굵기. 0이면 선이 없다), ease
inline bool turn(const Frame& canvas, const Frame& from, const Scene& s) {
    const Json& j = *s.transition; const string kind = j["kind"].str(); const bool fan = kind == "fan";
    if (!fan && kind != "ripple") return false;
    const int W = canvas.w, H = canvas.h; const double k = s.scale, f = ease(j["ease"].str("inOut"), s.progress);
    const Json& c = j["center"]; const double cx = c.size() ? c[0].num() * k : W / 2., cy = c.size() ? c[1].num() * k : H / 2.;
    const double far = hypot(max(cx, W - cx), max(cy, H - cy)), n = max(1., round(fan ? j["blades"].num(8) : j["waves"].num(5)));
    const double twist = j["twist"].num(fan ? .24 : 5), depth = clamp(j["depth"].num(.15), 0., .6), spin = j["spin"].num(fan ? 1 : -9), half = j["edge"].num(40) * k / 2;
    const double full = fan ? 2 * kPi * far / n : far;      // 진행 1에 해당하는 화면 바깥쪽 길이(픽셀)
    const double margin = half / full + .01, at = f * (1 + 2 * margin) - margin;
    Plane old(W, H), rim(W, H, 0);
    bands(H, [&](int y0, int y1) {
        for (int y = y0; y < y1; y++) for (int x = 0; x < W; x++) {
            double u = x + .5 - cx, v = y + .5 - cy, r = hypot(u, v) / far, angle = atan2(v, u), z, px, lip = half;
            if (fan) {
                double turn = (spin < 0 ? -1 : 1) * angle / (2 * kPi) * n + r * twist, d = turn - floor(turn);
                px = full * r; z = d - at; lip *= r;        // 날개 끝으로 갈수록 선이 굵다
                double seam = at <= 0 ? 1e9 : at >= 1 ? -1e9 : z > 0 ? min(z, 1 - d) : max(z, -d);   // 옆 날개와 닿는 쪽도 매끄럽게
                old.row(y)[x] = u8(255 * unit(seam * px + .5));
            } else {
                px = full; z = r * (1 - depth + depth * sin(n * angle + r * twist + f * spin)) - at;
                old.row(y)[x] = u8(255 * unit(z * px + .5));
            }
            if (half > 0) rim.row(y)[x] = u8(255 * unit(lip - fabs(z) * px + .5));
        }
    });
    blend(canvas, from, old);
    if (half > 0) tint(canvas, hex(j["color"].str("#fff2cf")), rim);
    return true;
}
}
