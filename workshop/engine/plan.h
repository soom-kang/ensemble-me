// 계획 파일 읽기와 공통 자료형. 좌표는 항상 1920×1080 기준, 시간은 곡 시작부터의 초.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <functional>
#include <map>
#include <memory>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
#include <dispatch/dispatch.h>

using std::clamp, std::max, std::min, std::string, std::vector;
using byte8 = unsigned char;
constexpr double kPi = 3.14159265358979323846;
constexpr double kRate = 60000.0 / 1001.0;   // 원본과 출력의 프레임률
constexpr int kSourceW = 1920, kSourceH = 1080;

[[noreturn]] inline void fail(const string& why) { throw std::runtime_error(why); }
inline void require(bool ok, const string& why) { if (!ok) fail(why); }

// 0..n-1을 여러 코어에서 나눠 실행한다.
template <class F> void parallel(int n, F&& f) {
    if (n < 2) { if (n == 1) f(0); return; }
    using Fn = std::remove_reference_t<F>;
    dispatch_apply_f(size_t(n), DISPATCH_APPLY_AUTO, (void*)&f, [](void* c, size_t i) { (*static_cast<Fn*>(c))(int(i)); });
}
// 화면의 행을 묶음으로 나눠 실행한다. f(시작 행, 끝 행)
template <class F> void bands(int rows, F&& f, int size = 48) {
    int n = (rows + size - 1) / size;
    parallel(n, [&](int i) { f(i * size, min(rows, (i + 1) * size)); });
}

struct Json {
    enum Kind { Null, Bool, Number, String, Array, Object } kind = Null;
    double n = 0;
    string s;
    vector<Json> a;
    vector<string> k;
    static const Json& none() { static const Json j; return j; }
    const Json& operator[](const char* key) const {
        for (size_t i = 0; i < k.size(); i++) if (k[i] == key) return a[i];
        return none();
    }
    const Json& operator[](const string& key) const { return (*this)[key.c_str()]; }
    const Json& operator[](int i) const { return i >= 0 && i < int(a.size()) ? a[i] : none(); }
    bool has(const char* key) const { return (*this)[key].kind != Null; }
    explicit operator bool() const { return kind != Null && !(kind == Bool && n == 0); }
    double num(double d = 0) const { return kind == Number || kind == Bool ? n : d; }
    string str(const string& d = "") const { return kind == String ? s : d; }
    int size() const { return int(a.size()); }
    auto begin() const { return a.begin(); }
    auto end() const { return a.end(); }
};

class JsonReader {
    const char *p, *e;
    void space() { while (p < e && (*p == ' ' || *p == '\n' || *p == '\r' || *p == '\t')) p++; }
    void want(char c) { space(); require(p < e && *p == c, string("JSON: '") + c + "' 필요"); p++; }
    string text() {
        string out; want('"');
        while (p < e && *p != '"') {
            if (*p != '\\') { out += *p++; continue; }
            require(++p < e, "JSON: 끝나지 않은 문자열");
            char c = *p++;
            if (c == 'u') {
                auto hex = [&] { require(e - p >= 4, "JSON: \\u"); unsigned v = std::stoul(string(p, 4), nullptr, 16); p += 4; return v; };
                unsigned v = hex();
                if (v >= 0xD800 && v < 0xDC00 && e - p >= 6 && p[0] == '\\' && p[1] == 'u') { p += 2; v = 0x10000 + ((v - 0xD800) << 10) + (hex() - 0xDC00); }
                if (v < 0x80) out += char(v);
                else if (v < 0x800) { out += char(0xC0 | v >> 6); out += char(0x80 | (v & 63)); }
                else if (v < 0x10000) { out += char(0xE0 | v >> 12); out += char(0x80 | (v >> 6 & 63)); out += char(0x80 | (v & 63)); }
                else { out += char(0xF0 | v >> 18); out += char(0x80 | (v >> 12 & 63)); out += char(0x80 | (v >> 6 & 63)); out += char(0x80 | (v & 63)); }
            } else out += c == 'n' ? '\n' : c == 't' ? '\t' : c == 'r' ? '\r' : c == 'b' ? '\b' : c == 'f' ? '\f' : c;
        }
        want('"'); return out;
    }
public:
    JsonReader(const string& s) : p(s.data()), e(s.data() + s.size()) {}
    Json value() {
        space(); require(p < e, "JSON: 내용이 끊김");
        Json j;
        if (*p == '{') {
            p++; j.kind = Json::Object; space();
            while (p < e && *p != '}') { j.k.push_back(text()); want(':'); j.a.push_back(value()); space(); if (p < e && *p == ',') { p++; space(); } }
            want('}');
        } else if (*p == '[') {
            p++; j.kind = Json::Array; space();
            while (p < e && *p != ']') { j.a.push_back(value()); space(); if (p < e && *p == ',') { p++; space(); } }
            want(']');
        } else if (*p == '"') { j.kind = Json::String; j.s = text(); }
        else if (!strncmp(p, "true", 4)) { j.kind = Json::Bool; j.n = 1; p += 4; }
        else if (!strncmp(p, "false", 5)) { j.kind = Json::Bool; p += 5; }
        else if (!strncmp(p, "null", 4)) p += 4;
        else { char* q; j.kind = Json::Number; j.n = strtod(p, &q); require(q != p, "JSON: 알 수 없는 값"); p = q; }
        return j;
    }
};
inline Json readJson(const string& path) {
    std::ifstream f(path); require(bool(f), "읽을 수 없음: " + path);
    std::stringstream b; b << f.rdbuf(); string s = b.str();
    return JsonReader(s).value();
}

// 8비트 평면 하나. 복사하면 같은 메모리를 가리킨다.
struct Plane {
    int w = 0, h = 0, stride = 0;
    byte8* p = nullptr;
    std::shared_ptr<void> own;
    Plane() = default;
    Plane(int W, int H, int fill = -1) : w(W), h(H), stride((W + 95) & ~31) {
        void* m = nullptr; require(!posix_memalign(&m, 64, size_t(stride) * (H + 1)), "메모리 부족");
        p = (byte8*)m; own = std::shared_ptr<void>(m, free);
        if (fill >= 0) memset(p, fill, size_t(stride) * H);
    }
    byte8* row(int y) const { return p + ptrdiff_t(y) * stride; }
    Plane part(int x, int y, int W, int H) const { Plane q = *this; q.p = row(y) + x; q.w = W; q.h = H; return q; }
    void copyFrom(const Plane& o) const { for (int y = 0; y < h; y++) memcpy(row(y), o.row(y), w); }
    void fill(int v) const { for (int y = 0; y < h; y++) memset(row(y), v, w); }
    explicit operator bool() const { return p; }
};

struct Color { double y = 16, u = 128, v = 128; };
inline Color fromRgb(double r, double g, double b) {
    return {16 + .182586 * r + .614231 * g + .062007 * b, 128 - .100644 * r - .338572 * g + .439216 * b, 128 + .439216 * r - .398942 * g - .040274 * b};
}
inline Color hex(const string& s, Color d = {}) {
    if (s.size() < 7 || s[0] != '#') return d;
    unsigned v = std::stoul(s.substr(1, 6), nullptr, 16);
    return fromRgb(v >> 16, v >> 8 & 255, v & 255);
}

// YUV 4:2:0 화면 한 장. BT.709, 제한 범위.
struct Frame {
    int w = 0, h = 0;
    Plane c[3];
    Frame() = default;
    Frame(int W, int H) : w(W), h(H) { c[0] = Plane(W, H); c[1] = Plane(W / 2, H / 2); c[2] = Plane(W / 2, H / 2); }
    Frame part(int x, int y, int W, int H) const {
        Frame f; f.w = W; f.h = H; f.c[0] = c[0].part(x, y, W, H);
        for (int i = 1; i < 3; i++) f.c[i] = c[i].part(x / 2, y / 2, W / 2, H / 2);
        return f;
    }
    void copyFrom(const Frame& o) const { parallel(3, [&](int i) { c[i].copyFrom(o.c[i]); }); }
    void fill(Color k) const { c[0].fill(int(lround(k.y))); c[1].fill(int(lround(k.u))); c[2].fill(int(lround(k.v))); }
    explicit operator bool() const { return bool(c[0]); }
};
inline byte8 u8(double v) { return byte8(clamp(v + .5, 0., 255.)); }

inline double unit(double v) { return clamp(v, 0., 1.); }
inline double smooth(double v) { v = unit(v); return v * v * (3 - 2 * v); }
inline double ease(const string& k, double v) {
    v = unit(v);
    if (k == "linear") return v;
    if (k == "in") return v * v * v;
    if (k == "out") return 1 - pow(1 - v, 3);
    if (k == "snap") return v >= 1 ? 1 : 1 - pow(2, -10 * v);
    if (k == "back") { double u = v - 1; return 1 + 2.70158 * u * u * u + 1.70158 * u * u; }
    if (k == "hold") return v >= 1 ? 1 : 0;
    return smooth(v);
}

struct Hit { double t; string who; double strength; double end = -1; };   // end는 지속·악구가 끝나는 시각. 없으면 -1

// 샷의 프레임 느낌. 24fps이면 0, 2, 5, 7, 10번째 프레임만 새로 합성하고 나머지는 같은 화면을 반복한다.
inline int cadence(int n, double fps) {
    if (fps >= 59 || fps <= 0) return n;
    double step = 60 / fps;
    int k = int(floor((n + 1e-6) / step));
    while (int(floor((k + 1) * step + 1e-6)) <= n) k++;
    return int(floor(k * step + 1e-6));
}
inline int frameAt(double t) { return int(lround(t * kRate)); }
inline double timeAt(int n) { return n / kRate; }
