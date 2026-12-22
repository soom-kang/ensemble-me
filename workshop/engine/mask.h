// 인물 마스크. 연주자마다 원본 파일과 프레임 번호로 저장한 회색 PNG.
#pragma once
#include "camera.h"
#include <cairo.h>
#include <filesystem>

inline Plane loadMask(const string& path) {
    if (!std::filesystem::exists(path)) return {};
    cairo_surface_t* s = cairo_image_surface_create_from_png(path.c_str());
    require(cairo_surface_status(s) == CAIRO_STATUS_SUCCESS, "마스크를 읽을 수 없음: " + path);
    int w = cairo_image_surface_get_width(s), h = cairo_image_surface_get_height(s), stride = cairo_image_surface_get_stride(s);
    const byte8* d = cairo_image_surface_get_data(s); Plane p(w, h);
    for (int y = 0; y < h; y++) { const byte8* q = d + size_t(y) * stride; byte8* o = p.row(y); for (int x = 0; x < w; x++) o[x] = q[4 * x]; }
    cairo_surface_destroy(s);
    return p;
}
inline string maskPath(const string& dir, int file, int frame) {
    char b[64]; snprintf(b, sizeof b, "/%02d/%06d.png", file, frame); return dir + b;
}
