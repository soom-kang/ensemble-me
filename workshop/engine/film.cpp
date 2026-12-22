// 한 곡을 렌더한다. 원본 디코드 → 구도와 칸 → 색 → 효과 → 그래픽 → 하드웨어 인코드.
// film <resolved.json> --size 720 --from 0 --to 100 --out x.mp4      영상(소리 없음)
// film <resolved.json> --size 1080 --frames 10,20                    화면을 yuv420p로 표준 출력에
#include "scene.h"
#include LOOK
#include <librsvg/rsvg.h>
#include <atomic>
#include <chrono>
#include <condition_variable>
#include <deque>
#include <future>
#include <iostream>
#include <set>
#include <thread>
extern "C" {
#include <libavcodec/avcodec.h>
#include <libavformat/avformat.h>
#include <libavutil/opt.h>
}
constexpr AVRational kTick = {1001, 60000};
int av(int n) { if (n < 0) { char m[256]; av_strerror(n, m, sizeof m); fail(m); } return n; }

template <class T> class Queue {
    std::mutex m; std::condition_variable cv; std::deque<T> q; size_t cap; bool closed = false;
public:
    explicit Queue(size_t n) : cap(n) {}
    bool push(T v) { std::unique_lock l(m); cv.wait(l, [&] { return q.size() < cap || closed; }); if (closed) return false; q.push_back(std::move(v)); cv.notify_all(); return true; }
    bool pop(T& v) { std::unique_lock l(m); cv.wait(l, [&] { return !q.empty() || closed; }); if (q.empty()) return false; v = std::move(q.front()); q.pop_front(); cv.notify_all(); return true; }
    void close() { std::lock_guard l(m); closed = true; cv.notify_all(); }
};

struct Part { string path; int file, first, last, start; };
struct Shot { const Json* j; int at, end; double fps; vector<Hit> reactions = {}; };

Frame wrap(AVFrame* f) {
    auto own = std::shared_ptr<AVFrame>(av_frame_clone(f), [](AVFrame* p) { av_frame_free(&p); });
    Frame r; r.w = f->width; r.h = f->height;
    for (int i = 0; i < 3; i++) { Plane& p = r.c[i]; p.w = i ? r.w / 2 : r.w; p.h = i ? r.h / 2 : r.h; p.stride = own->linesize[i]; p.p = own->data[i]; p.own = own; }
    return r;
}
// want: 곡 안의 프레임 번호(오름차순). 필요한 프레임만 넘긴다.
void decode(const vector<Part>& parts, const vector<int>& want, const std::function<bool(int, Frame)>& give) {
    size_t w = 0;
    for (auto& part : parts) {
        int len = part.last - part.first;
        while (w < want.size() && want[w] < part.start) w++;
        if (w == want.size() || want[w] >= part.start + len) continue;
        AVFormatContext* in = nullptr; av(avformat_open_input(&in, part.path.c_str(), nullptr, nullptr)); av(avformat_find_stream_info(in, nullptr));
        int vi = av(av_find_best_stream(in, AVMEDIA_TYPE_VIDEO, -1, -1, nullptr, 0)); auto st = in->streams[vi];
        for (unsigned i = 0; i < in->nb_streams; i++) if (int(i) != vi) in->streams[i]->discard = AVDISCARD_ALL;
        auto ctx = avcodec_alloc_context3(avcodec_find_decoder(st->codecpar->codec_id)); av(avcodec_parameters_to_context(ctx, st->codecpar));
        ctx->thread_count = 10; av(avcodec_open2(ctx, ctx->codec ? ctx->codec : avcodec_find_decoder(st->codecpar->codec_id), nullptr));
        AVPacket* pkt = av_packet_alloc(); AVFrame* f = av_frame_alloc(); bool stop = false;
        while (!stop && w < want.size() && want[w] < part.start + len) {
            int target = part.first + want[w] - part.start;
            av(av_seek_frame(in, vi, av_rescale_q(target, kTick, st->time_base), AVSEEK_FLAG_BACKWARD)); avcodec_flush_buffers(ctx);
            bool jump = false, ended = false;
            while (!stop && !jump && !ended) {
                int rc = av_read_frame(in, pkt);
                if (rc >= 0 && pkt->stream_index != vi) { av_packet_unref(pkt); continue; }
                av(avcodec_send_packet(ctx, rc < 0 ? nullptr : pkt)); av_packet_unref(pkt);
                while (!stop && !jump) {
                    int r = avcodec_receive_frame(ctx, f); if (r == AVERROR_EOF) { ended = true; break; } if (r == AVERROR(EAGAIN)) break; av(r);
                    int pos = part.start + int(av_rescale_q(f->best_effort_timestamp, st->time_base, kTick)) - part.first;
                    if (w == want.size() || want[w] >= part.start + len) { ended = true; break; }
                    if (pos < want[w]) continue;
                    require(pos == want[w], "원본에 없는 프레임: " + part.path + " " + std::to_string(part.first + want[w] - part.start));
                    require(f->width == kSourceW && f->height == kSourceH && f->format == AV_PIX_FMT_YUV420P, "원본은 1920×1080 yuv420p여야 한다");
                    stop = !give(pos, wrap(f)); w++;
                    if (w == want.size() || want[w] >= part.start + len) ended = true;
                    else jump = want[w] - pos > 90;
                }
            }
            if (ended && !stop) require(w == want.size() || want[w] >= part.start + len, "원본이 계획보다 짧다: " + part.path);
        }
        av_frame_free(&f); av_packet_free(&pkt); avcodec_free_context(&ctx); avformat_close_input(&in);
        if (stop) return;
    }
    require(w == want.size(), "원본 범위를 벗어난 시각");
}

struct Encoder {
    AVCodecContext* c = nullptr; AVFormatContext* f = nullptr; AVStream* st = nullptr; AVPacket* pkt = av_packet_alloc(); int64_t count = 0, wrote = 0;
    Encoder(const string& path, int W, int H) {
        av(avformat_alloc_output_context2(&f, nullptr, "mp4", path.c_str()));
        auto codec = avcodec_find_encoder_by_name("h264_videotoolbox"); require(codec, "이 세션에서 하드웨어 인코더를 쓸 수 없다");
        c = avcodec_alloc_context3(codec); c->width = W; c->height = H; c->time_base = kTick; c->framerate = {60000, 1001}; c->pix_fmt = AV_PIX_FMT_YUV420P;
        c->gop_size = 60; c->max_b_frames = 0; c->bit_rate = H >= 1080 ? 20000000 : H >= 720 ? 6000000 : 1800000;
        c->color_primaries = AVCOL_PRI_BT709; c->color_trc = AVCOL_TRC_BT709; c->colorspace = AVCOL_SPC_BT709; c->color_range = AVCOL_RANGE_MPEG; c->flags |= AV_CODEC_FLAG_GLOBAL_HEADER;
        av(av_opt_set(c->priv_data, "profile", "high", 0)); av(av_opt_set(c->priv_data, "allow_sw", "0", 0));
        int rc = avcodec_open2(c, codec, nullptr); require(rc >= 0, "이 세션에서 하드웨어 인코더를 열 수 없다");
        st = avformat_new_stream(f, nullptr); st->time_base = {1, 60000}; st->avg_frame_rate = st->r_frame_rate = {60000, 1001}; av(avcodec_parameters_from_context(st->codecpar, c)); st->codecpar->codec_tag = 0;
        av(avio_open(&f->pb, path.c_str(), AVIO_FLAG_WRITE)); AVDictionary* o = nullptr; av_dict_set(&o, "video_track_timescale", "60000", 0); av(avformat_write_header(f, &o)); av_dict_free(&o);
    }
    void drain() { for (;;) { int r = avcodec_receive_packet(c, pkt); if (r == AVERROR(EAGAIN) || r == AVERROR_EOF) return; av(r); pkt->dts = pkt->pts; pkt->duration = 1; av_packet_rescale_ts(pkt, kTick, st->time_base); pkt->stream_index = st->index; wrote++; av(av_interleaved_write_frame(f, pkt)); } }
    void send(const Frame& v, int times) {
        AVFrame* a = av_frame_alloc(); a->width = v.w; a->height = v.h; a->format = AV_PIX_FMT_YUV420P;
        a->color_primaries = c->color_primaries; a->color_trc = c->color_trc; a->colorspace = c->colorspace; a->color_range = c->color_range;
        for (int i = 0; i < 3; i++) { a->data[i] = v.c[i].p; a->linesize[i] = v.c[i].stride; auto* own = new std::shared_ptr<void>(v.c[i].own); a->buf[i] = av_buffer_create(v.c[i].p, size_t(v.c[i].stride) * v.c[i].h, [](void* o, uint8_t*) { delete static_cast<std::shared_ptr<void>*>(o); }, own, AV_BUFFER_FLAG_READONLY); }
        while (times--) { a->pts = count++; a->duration = 1; int r; while ((r = avcodec_send_frame(c, a)) == AVERROR(EAGAIN)) drain(); av(r); drain(); }
        av_frame_free(&a);
    }
    void finish() { av(avcodec_send_frame(c, nullptr)); drain(); require(wrote == count, "인코더가 프레임을 빠뜨렸다"); av(av_write_trailer(f)); av(avio_closep(&f->pb)); avcodec_free_context(&c); avformat_free_context(f); av_packet_free(&pkt); }
};

// 투명 그래픽 한 장. 알파가 있는 범위만 남긴다.
struct Cel { int x0 = 0, y0 = 0, x1 = 0, y1 = 0; int stride = 0; vector<byte8> px; };
std::shared_ptr<Cel> raster(const string& path, int W, int H) {
    auto c = std::make_shared<Cel>(); c->stride = W * 4; c->px.assign(size_t(W) * H * 4, 0);
    auto surface = cairo_image_surface_create_for_data(c->px.data(), CAIRO_FORMAT_ARGB32, W, H, W * 4); auto cr = cairo_create(surface);
    if (path.ends_with(".png")) {
        auto png = cairo_image_surface_create_from_png(path.c_str()); require(cairo_surface_status(png) == CAIRO_STATUS_SUCCESS, "그래픽을 읽을 수 없음: " + path);
        cairo_scale(cr, double(W) / cairo_image_surface_get_width(png), double(H) / cairo_image_surface_get_height(png)); cairo_set_source_surface(cr, png, 0, 0); cairo_paint(cr); cairo_surface_destroy(png);
    } else {
        GError* e = nullptr; GFile* file = g_file_new_for_path(path.c_str()); RsvgHandle* h = rsvg_handle_new_from_gfile_sync(file, RSVG_HANDLE_FLAG_UNLIMITED, nullptr, &e);
        require(h, "SVG를 읽을 수 없음: " + path + (e ? string(" ") + e->message : "")); RsvgRectangle v = {0, 0, double(W), double(H)};
        require(rsvg_handle_render_document(h, cr, &v, &e), "SVG를 그릴 수 없음: " + path + (e ? string(" ") + e->message : "")); g_object_unref(h); g_object_unref(file);
    }
    cairo_surface_flush(surface); cairo_destroy(cr); cairo_surface_destroy(surface);
    int x0 = W, x1 = 0, y0 = H, y1 = 0;
    for (int y = 0; y < H; y++) { const uint32_t* q = (const uint32_t*)&c->px[size_t(y) * W * 4]; int a = 0; while (a < W && !(q[a] >> 24)) a++; if (a == W) continue; int b = W; while (!(q[b - 1] >> 24)) b--; x0 = min(x0, a); x1 = max(x1, b); y0 = min(y0, y); y1 = y + 1; }
    if (x1 <= x0) { c->px = {}; return c; }
    c->x0 = x0 & ~1; c->y0 = y0 & ~1; c->x1 = min(W, (x1 + 1) & ~1); c->y1 = min(H, (y1 + 1) & ~1);
    vector<byte8> tight(size_t(c->x1 - c->x0) * 4 * (c->y1 - c->y0)); c->stride = (c->x1 - c->x0) * 4;
    for (int y = c->y0; y < c->y1; y++) memcpy(&tight[size_t(y - c->y0) * c->stride], &c->px[size_t(y) * W * 4 + 4 * c->x0], c->stride);
    c->px = std::move(tight); return c;
}
enum Mix { Normal, Multiply, Screen };
void lay(const Frame& d, const Cel& c, const Plane& hold, float opacity, Mix mix) {
    if (c.x1 <= c.x0 || opacity <= 0) return;
    bands((c.y1 - c.y0) / 2, [&](int b0, int b1) {
        for (int j = b0; j < b1; j++) {
            int y = c.y0 + 2 * j; byte8 *u = d.c[1].row(y / 2), *v = d.c[2].row(y / 2);
            for (int x = c.x0; x < c.x1; x += 2) {
                const byte8* q = &c.px[size_t(y - c.y0) * c.stride + 4 * (x - c.x0)]; const byte8* q2 = q + c.stride;
                if (!(q[3] | q[7] | q2[3] | q2[7])) continue;
                float b = 0, g = 0, r = 0, a = 0;
                for (int n = 0; n < 4; n++) {
                    const byte8* z = (n > 1 ? q2 : q) + 4 * (n & 1); if (!z[3]) continue; int px = x + (n & 1), py = y + (n >> 1);
                    float k = opacity; if (hold) k *= 1 - hold.row(py)[px] / 255.f;
                    float B = z[0] * k, G = z[1] * k, R = z[2] * k, A = z[3] * k; byte8& o = d.c[0].row(py)[px];
                    if (mix == Normal) o = byte8(o + (16.f - o) * A / 255 + .182586f * R + .614231f * G + .062007f * B + .5f);
                    else { float l = (.2126f * R + .7152f * G + .0722f * B) / 255, s = (o - 16) / 219.f, e = mix == Multiply ? s * (1 - A / 255 + l) : s + l - s * l; o = byte8(clamp(16.5f + 219 * e, 16.f, 235.f)); }
                    b += B; g += G; r += R; a += A;
                }
                float w = mix == Normal ? 1 : .6f;
                u[x / 2] = u8(u[x / 2] + w * ((128.f - u[x / 2]) * a / 1020 + (-.100644f * r - .338572f * g + .439216f * b) / 4));
                v[x / 2] = u8(v[x / 2] + w * ((128.f - v[x / 2]) * a / 1020 + (.439216f * r - .398942f * g - .040274f * b) / 4));
            }
        }
    }, 16);
}
// 앞으로 쓸 그림을 여러 코어에서 미리 읽는다.
template <class T> struct Ahead {
    std::map<string, std::shared_future<T>> made; std::deque<string> order; size_t keep; std::function<T(const string&)> load;
    Ahead(size_t k, std::function<T(const string&)> f) : keep(k), load(std::move(f)) {}
    void want(const string& p) {
        if (made.count(p)) return;
        auto job = std::make_shared<std::packaged_task<T()>>([this, p] { return load(p); }); made[p] = job->get_future().share(); order.push_back(p);
        dispatch_async_f(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), new auto(job), [](void* c) { auto* j = static_cast<std::shared_ptr<std::packaged_task<T()>>*>(c); (**j)(); delete j; });
        while (order.size() > keep) { made.erase(order.front()); order.pop_front(); }
    }
    T get(const string& p) { want(p); return made[p].get(); }
};

struct Layer { const Json* j; int at, end; vector<std::pair<int, string>> cels; bool behind; vector<string> who; float opacity; Mix mix; };

struct Engine {
    Json plan; int W, H, total = 0; vector<Part> parts; vector<Shot> shots; vector<Layer> layers; vector<Hit> hits; std::map<string, string> maskDirs;
    std::map<int, Frame> stills; Ahead<std::shared_ptr<Cel>> cels; Ahead<Plane> masks; std::map<string, Cut> cuts;
    bool follows = false;       // 형식 2. 샷마다 follow로 고른 reactions를 쓴다
    Engine(const string& path, int size) : plan(readJson(path)), W(size * 16 / 9), H(size),
        cels(400, [this](const string& p) { return raster(p, W, H); }), masks(48, loadMask) {
        for (auto& p : plan["parts"]) { Part q{p["path"].str(), int(p["number"].num()), int(p["firstFrame"].num()), int(p["lastFrame"].num()), total}; total += q.last - q.first; parts.push_back(q); }
        auto& s = plan["shots"]; for (int i = 0; i < s.size(); i++) shots.push_back({&s[i], frameAt(s[i]["at"].num()), i + 1 < s.size() ? frameAt(s[i + 1]["at"].num()) : total, s[i]["fps"].num(plan["fps"].num(24))});
        require(!shots.empty() && shots[0].at == 0, "첫 샷은 0초에 시작해야 한다");
        for (auto& l : plan["layers"]) {
            Layer q{&l, int(l["atFrame"].num()), int(l["endFrame"].num()), {}, l["depth"].str("front") == "behind", {}, float(l["opacity"].num(1)), l["blend"].str() == "multiply" ? Multiply : l["blend"].str() == "screen" ? Screen : Normal};
            for (auto& c : l["cels"]) q.cels.push_back({int(c[0].num()), c[1].str()});
            if (l["who"].kind == Json::Array) for (auto& w : l["who"]) q.who.push_back(w.str()); else if (l.has("who")) q.who.push_back(l["who"].str());
            layers.push_back(q);
        }
        for (auto& h : plan["hits"]) hits.push_back({h["t"].num(), h["who"].str(), h["strength"].num()});
        follows = plan["format"].num() == 2;
        if (follows) for (auto& q : shots) {
            for (auto& h : (*q.j)["reactions"]) q.reactions.push_back({h["t"].num(), "", h["strength"].num(), h["end"].num(-1)});
            std::sort(q.reactions.begin(), q.reactions.end(), [](const Hit& a, const Hit& b) { return a.t < b.t; });
        }
        for (auto& m : plan["masks"]) maskDirs[m[0].str()] = m[1].str();
    }
    int shotAt(int n) const { int i = 0; while (i + 1 < int(shots.size()) && shots[i + 1].at <= n) i++; return i; }
    int shown(int n) const { auto& s = shots[shotAt(n)]; return max(s.at, cadence(n, s.fps)); }
    string maskName(const string& who, int pos) const { auto d = maskDirs.find(who); if (d != maskDirs.end()) for (auto& p : parts) if (pos >= p.start && pos < p.start + p.last - p.first) return maskPath(d->second, p.file, p.first + pos - p.start); return ""; }
    const string* celAt(const Layer& l, int n) const {
        if (n < l.at || n >= l.end || l.cels.empty()) return nullptr;
        auto it = std::upper_bound(l.cels.begin(), l.cels.end(), n, [](int v, const auto& c) { return v < c.first; });
        return it == l.cels.begin() || std::prev(it)->second.empty() ? nullptr : &std::prev(it)->second;
    }
    // 화면이 바뀌는지 판단하는 값
    string stateAt(int n) const { string k = std::to_string(shotAt(n)) + ":" + std::to_string(shown(n)); for (auto& l : layers) if (auto c = celAt(l, n)) k += "|" + *c; return k; }
    void prepare(int n) { for (auto& l : layers) if (auto c = celAt(l, n)) { cels.want(*c); if (l.behind) for (auto& w : l.who) masks.want(maskName(w, shown(n))); } }
    void loadStills(int a, int b) {
        std::set<int> want; for (auto& s : shots) if (s.at < b && s.end > a) for (auto& p : (*s.j)["panels"]) if (p.has("still")) want.insert(clamp(frameAt(p["still"].num()), 0, total - 1));
        for (auto& s : shots) if (s.at < b && s.end > a && s.j->has("still")) want.insert(clamp(frameAt((*s.j)["still"].num()), 0, total - 1));
        if (!want.empty()) decode(parts, vector<int>(want.begin(), want.end()), [&](int p, Frame f) { stills[p] = f; return true; });
    }
    const Frame& from(const Json& j, const Frame& src) { return j.has("still") ? stills.at(clamp(frameAt(j["still"].num()), 0, total - 1)) : src; }
    // 샷 하나를 그린다. 마스크를 그릴 때는 mask에 원본 좌표의 마스크를 넣고 out에 결과를 받는다.
    void draw(const Json& shot, const Frame& src, double t, const Scene& s, Frame& canvas, const Plane* mask = nullptr, Plane* out = nullptr) {
        const Json& base = shot.has("grade") ? shot["grade"] : plan["grade"]; auto& panels = shot["panels"];
        if (!panels.size()) {
            Box b = viewAt(shot["view"], t); camera(b, -1, s); b = cover(b, 16. / 9);
            if (mask) { shoot(*mask, b, 1, W, H, 0, 0, *out); return; }
            shoot(from(shot, src), b, W, H, 0, 0, canvas); if (auto g = toneFor(base, tone)) applyTone(canvas, *g, base["strength"].num(1)); return;
        }
        if (mask) out->fill(0); else canvas.fill(hex(shot["paper"].str("#050a16")));
        for (int i = 0; i < panels.size(); i++) {
            auto& p = panels[i]; bool open = t + 1e-6 >= p["opens"].num(-1); if (!open && !p.has("closed")) continue; if (p.has("closes") && t >= p["closes"].num()) continue;
            auto& e = p["border"]; Points q = shapeAt(p["shape"], t); double wide = e["width"].num(), rough = p["rough"].num(e["rough"].num()); int seed = int(p["seed"].num(i));
            string key = std::to_string(wide) + "," + std::to_string(rough) + "," + std::to_string(seed); for (auto [x, y] : q) key += ";" + std::to_string(x) + "," + std::to_string(y);
            if (cuts.size() > 64) cuts.clear(); auto [it, fresh] = cuts.try_emplace(key); if (fresh) it->second = cutShape(q, wide, rough, seed, W, H); const Cut& c = it->second;
            if (!c.w) continue;
            Box b = viewAt(p["view"], t); camera(b, i, s); b = cover(b, double(c.fw) / c.fh);
            if (mask) {
                bool live = !p.has("still"); Plane m(c.w, c.h, 0); if (live) shoot(*mask, b, 1, c.fw, c.fh, c.x - c.fx, c.y - c.fy, m);
                if (c.whole) out->part(c.x, c.y, c.w, c.h).copyFrom(m); else { Plane o = out->part(c.x, c.y, c.w, c.h); blend(o, m, c.fill, false); if (wide > 0) blend(o, Plane(c.w, c.h, 0), c.edge, false); }
                continue;
            }
            const Json& grade = open ? (p.has("grade") ? p["grade"] : base) : p["closed"]; auto g = toneFor(grade, tone);
            Frame target = c.whole ? canvas : Frame(c.w, c.h); shoot(from(p, src), b, c.fw, c.fh, c.x - c.fx, c.y - c.fy, target);
            if (g) applyTone(target, *g, grade["strength"].num(1)); if (c.whole) continue;
            Frame o = canvas.part(c.x, c.y, c.w, c.h); blend(o, target, c.fill); if (wide > 0) tint(o, hex(e["color"].str("#081835")), c.edge);
        }
    }
    Frame compose(int n, const Frame& src) {
        int i = shotAt(n), pos = shown(n); auto& shot = shots[i]; const Json& j = *shot.j; double t = timeAt(pos); Frame canvas(W, H);
        Scene s; s.t = t; s.frame = pos; s.shot = i; s.shotT = t - timeAt(shot.at); s.shotDur = timeAt(shot.end - shot.at); s.scale = H / 1080.; s.params = &plan["look"]["params"]; s.plan = &plan; s.shotPlan = &j; s.transition = &j["transition"]; s.source = src; s.hits = &hits; if (follows) s.reactions = &shot.reactions;
        std::map<string, Plane> made; Scene bare = s;
        s.maskOf = [&](const string& who) -> Plane {
            if (made.count(who)) return made[who]; Plane all = masks.get(maskName(who, pos)); if (!all) return made[who] = Plane();
            Plane m(W, H); Frame none; draw(j, src, t, bare, none, &all, &m); return made[who] = m;
        };
        draw(j, src, t, s, canvas);
        double dur = j["transition"]["dur"].num();
        if (i > 0 && dur > 0 && s.shotT < dur) {
            auto& last = shots[i - 1]; Scene o = s; o.shot = i - 1; o.shotPlan = last.j; if (follows) o.reactions = &last.reactions; Frame old(W, H), to(W, H); draw(*last.j, src, timeAt(last.end), o, old); to.copyFrom(canvas);
            s.progress = unit((s.shotT + .5 / kRate) / dur); if (!::transition(canvas, old, to, s)) builtinTransition(canvas, old, j["transition"], s.progress);
        }
        beforeGraphics(canvas, s);
        const Json& g = j.has("grade") ? j["grade"] : plan["grade"]; film(canvas, pos, g["grain"].num(1), g["vignette"].num(1));
        for (int pass = 0; pass < 2; pass++) for (auto& l : layers) if (l.behind == !pass) if (auto c = celAt(l, n)) {
            Plane hold; if (l.behind) for (auto& w : l.who) if (Plane m = s.mask(w)) { if (!hold) { hold = Plane(W, H); hold.copyFrom(m); } else bands(H, [&](int a, int b) { for (int y = a; y < b; y++) for (int x = 0; x < W; x++) hold.row(y)[x] = max(hold.row(y)[x], m.row(y)[x]); }); }
            lay(canvas, *cels.get(*c), hold, l.opacity, l.mix);
        }
        afterGraphics(canvas, s);
        double in = plan["fade"]["in"].num(.12), out = plan["fade"]["out"].num(.18), a = min(in > 0 ? smooth((t + 1 / kRate) / in) : 1, out > 0 ? smooth((timeAt(total) - t - 1 / kRate) / out) : 1);
        if (a < 1) for (int c = 0; c < 3; c++) for (int y = 0; y < canvas.c[c].h; y++) for (int x = 0; x < canvas.c[c].w; x++) { byte8& o = canvas.c[c].row(y)[x]; double z = c ? 128 : 16; o = u8(z + a * (o - z)); }
        return canvas;
    }
};

int main(int argc, char** argv) try {
    require(argc > 1, "계획 파일이 필요하다"); std::map<string, string> o; for (int i = 2; i + 1 < argc; i += 2) o[argv[i]] = argv[i + 1];
    av_log_set_level(AV_LOG_ERROR); Engine e(argv[1], o.count("--size") ? std::stoi(o["--size"]) : 720);
    if (o.count("--frames")) {
        vector<int> list; std::stringstream in(o["--frames"]); string v; while (std::getline(in, v, ',')) list.push_back(clamp(std::stoi(v), 0, e.total - 1));
        e.loadStills(list.front(), list.back() + 1); std::set<int> want; for (int n : list) { want.insert(e.shown(n)); e.prepare(n); }
        std::map<int, Frame> got; decode(e.parts, vector<int>(want.begin(), want.end()), [&](int p, Frame f) { got[p] = f; return true; });
        for (int n : list) { Frame f = e.compose(n, got.at(e.shown(n))); for (auto& c : f.c) for (int y = 0; y < c.h; y++) fwrite(c.row(y), 1, c.w, stdout); }
        return 0;
    }
    int a = o.count("--from") ? std::stoi(o["--from"]) : 0, b = o.count("--to") ? std::stoi(o["--to"]) : e.total; require(a >= 0 && a < b && b <= e.total, "렌더할 구간이 곡 범위를 벗어났다"); require(o.count("--out"), "--out이 필요하다");
    e.loadStills(a, b); struct Step { int n, times, pos; }; vector<Step> steps; string last; vector<int> want;
    for (int n = a; n < b; n++) { string k = e.stateAt(n); if (n > a && k == last) { steps.back().times++; continue; } last = k; int p = e.shown(n); steps.push_back({n, 1, p}); if (want.empty() || want.back() != p) want.push_back(p); }
    Queue<std::pair<int, Frame>> source(12); Queue<std::pair<Frame, int>> done(6); std::exception_ptr bad; std::mutex lock; std::atomic<bool> broken = false;
    auto guard = [&](auto f) { try { f(); } catch (...) { std::lock_guard l(lock); if (!bad) bad = std::current_exception(); broken = true; } source.close(); if (broken) done.close(); };
    std::thread reader([&] { guard([&] { decode(e.parts, want, [&](int p, Frame f) { return source.push({p, f}); }); }); });
    std::thread writer([&] { guard([&] { Encoder enc(o["--out"], e.W, e.H); std::pair<Frame, int> v; while (done.pop(v)) enc.send(v.first, v.second); if (!broken) enc.finish(); }); });
    auto t0 = std::chrono::steady_clock::now(); size_t i = 0; int tick = 0;
    try {
        std::pair<int, Frame> cur{-1, {}};
        for (; i < steps.size() && !broken; i++) {
            for (size_t k = i; k < min(steps.size(), i + 14); k++) e.prepare(steps[k].n);
            while (cur.first != steps[i].pos) if (!source.pop(cur)) break; if (cur.first != steps[i].pos) break;
            if (!done.push({e.compose(steps[i].n, cur.second), steps[i].times})) break;
            int pct = int(100. * (steps[i].n - a) / (b - a)); if (pct >= tick + 10) { tick = pct / 10 * 10; std::cerr << tick << "% "; }
        }
    } catch (...) { std::lock_guard l(lock); if (!bad) bad = std::current_exception(); broken = true; }
    source.close(); done.close(); reader.join(); writer.join(); if (bad) std::rethrow_exception(bad); require(i == steps.size(), "렌더가 끝나지 않았다");
    double sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(); std::cerr << "100% " << b - a << "프레임 " << sec << "초\n";
    return 0;
} catch (std::exception& x) { std::cerr << "\n오류: " << x.what() << std::endl; return 1; }
