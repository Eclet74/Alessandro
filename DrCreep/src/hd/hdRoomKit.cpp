/*
 * HD room backdrop kit (stanze.txt, written by tools/hd-pack/roomkit.py)
 *
 *  stanza CASTLE ROOM                       start of a room (castle name in lower case)
 *  muro IMAGE W H                           seamless wall tile, W x H engine px
 *  pezzo IMAGE X Y W H                      static piece (niche with its content, wall piece)
 *  fiamma X Y SIZE giallo|blu               candle / burner flame (X, Y = base of the flame)
 *  bolle X Y W H R G B N                    N bubbles rising in the liquid rectangle
 *  luce X Y RADIUS R G B STRENGTH FLICKER   additive light, flickering by FLICKER (0..1)
 *  evento IMAGE FRAMES FPS MIN MAX X Y W H  frames IMAGE_f1..fN played now and then (every MIN..MAX s);
 *                                           MIN = MAX = 0: played in an endless loop (turning gears)
 *  fine
 *
 * Coordinates are engine pixels of the room (320x200). The wall and the pieces are composed once
 * per room into a cached texture; the effects are drawn by code on top of it at every frame.
 * Decorations never interact with the game.
 */
#include "../stdafx.h"
#include "../vic-ii/sprite.h"
#include "../vic-ii/screen.h"
#include "hdRenderer.h"
#include <fstream>
#include <sstream>
#include <cstring>
#include <algorithm>
#include <cmath>

static const int KIT_X = 24, KIT_Y = 50;      // bitmap position on the engine surface (BMP_X, BMP_Y)
static const float KIT_VEIL = 0.10f;           // share of the room colour laid over the backdrop

// C64 palette (as in hdRenderer.cpp)
static const uint8_t gKitPal[16][3] = {
    {0x00,0x00,0x00},{0xFF,0xFF,0xFF},{0x68,0x37,0x2b},{0x70,0xa4,0xb2},
    {0x6f,0x3d,0x86},{0x58,0x8d,0x43},{0x35,0x28,0x79},{0xb8,0xc7,0x6f},
    {0x6f,0x4f,0x25},{0x43,0x39,0x00},{0x9a,0x67,0x59},{0x44,0x44,0x44},
    {0x6c,0x6c,0x6c},{0x9a,0xd2,0x84},{0x6c,0x5e,0xb5},{0x95,0x95,0x95}};

void cHDRenderer::kitLoad() {
    mKitRooms.clear();
    std::ifstream f(mPath + "stanze.txt");
    std::string line;
    sKitRoom *room = nullptr;
    while (std::getline(f, line)) {
        size_t hash = line.find('#');
        if (hash != std::string::npos) line = line.substr(0, hash);
        std::istringstream ss(line);
        std::string key;
        if (!(ss >> key)) continue;
        if (key == "stanza") {
            std::string castle; int r = 0;
            ss >> castle >> r;
            std::transform(castle.begin(), castle.end(), castle.begin(), ::tolower);
            room = &mKitRooms[castle + "_" + std::to_string(r)];
            *room = sKitRoom();
        } else if (!room) {
            continue;
        } else if (key == "muro") {
            ss >> room->wall >> room->wallW >> room->wallH;
        } else if (key == "pezzo") {
            sKitPiece p; ss >> p.name >> p.x >> p.y >> p.w >> p.h;
            room->pieces.push_back(p);
        } else if (key == "fiamma") {
            sKitFx e; e.type = 1; std::string col;
            ss >> e.x >> e.y >> e.size >> col;
            e.blue = (col == "blu");
            room->fx.push_back(e);
        } else if (key == "bolle") {
            sKitFx e; e.type = 2; int r = 255, g = 255, b = 255;
            ss >> e.x >> e.y >> e.w >> e.h >> r >> g >> b >> e.n;
            e.rgb = (r << 16) | (g << 8) | b;
            room->fx.push_back(e);
        } else if (key == "luce") {
            sKitFx e; e.type = 3; int r = 255, g = 255, b = 255;
            ss >> e.x >> e.y >> e.size >> r >> g >> b >> e.strength >> e.flicker;
            e.rgb = (r << 16) | (g << 8) | b;
            room->fx.push_back(e);
        } else if (key == "evento") {
            sKitFx e; e.type = 4;
            ss >> e.name >> e.frames >> e.fps >> e.minS >> e.maxS >> e.x >> e.y >> e.w >> e.h;
            room->fx.push_back(e);
        } else if (key == "fine") {
            room = nullptr;
        }
    }
}

void cHDRenderer::roomKitSet(const std::string &pCastle, int pRoom, int pColour) {
    std::string c = pCastle;
    std::transform(c.begin(), c.end(), c.begin(), ::tolower);
    mKitKey = c.empty() ? std::string() : c + "_" + std::to_string(pRoom);
    mKitColour = pColour & 15;
    kitPreload(pCastle, pRoom);         // (0.72.0) at once if the door passage did not
    mKitNext.clear();
    mKitStart.clear();
}

// (0.72.0) Reads (and scales) every picture of a room's kit ahead of time: the wall, the
// pieces and every frame of its animated events, so nothing is read from disk while the
// room is played (an event's frames were loaded the first time they showed, a stutter).
// Queued for the next room while the player walks into the door tunnel, and on entry, then
// read a few milliseconds a frame (kitPreloadStep), so the tunnel keeps moving.
void cHDRenderer::kitPreload(const std::string &pCastle, int pRoom) {
    if (!mEnabled || pCastle.empty()) return;
    std::string c = pCastle;
    std::transform(c.begin(), c.end(), c.begin(), ::tolower);
    auto it = mKitRooms.find(c + "_" + std::to_string(pRoom));
    if (it == mKitRooms.end()) return;
    const sKitRoom &room = it->second;
    const int S = mScale;
    auto add = [&](const std::string &n, float w, float h) {
        mPreload.push_back({ n, (int)std::lround(w * S), (int)std::lround(h * S) }); };
    add(room.wall, room.wallW, room.wallH);
    for (const auto &p : room.pieces)
        add(p.name, p.w, p.h);
    for (const auto &e : room.fx) {
        if (e.name.empty() || e.frames <= 1) continue;
        for (int f = 1; f <= e.frames; ++f) {
            std::ostringstream n; n << e.name << "_f" << f;
            add(n.str(), e.w, e.h);
        }
    }
}

void cHDRenderer::kitPreloadStep(uint32_t pBudgetMs) {
    if (mPreload.empty()) return;
    const uint32_t t0 = SDL_GetTicks();
    while (!mPreload.empty() && SDL_GetTicks() - t0 < pBudgetMs) {
        const sPreload p = mPreload.front();
        mPreload.pop_front();
        textureGet(p.name, p.w, p.h, -1);
    }
}

std::string cHDRenderer::roomTheme() const {
    if (!mEnabled || mKitKey.empty()) return std::string();
    auto it = mKitRooms.find(mKitKey);
    if (it == mKitRooms.end() || it->second.wall.compare(0, 5, "muro_") != 0) return std::string();
    return it->second.wall.substr(5);
}

bool cHDRenderer::kitAnimated() const {
    if (!mRoomMode || mKitKey.empty()) return false;
    auto it = mKitRooms.find(mKitKey);
    return it != mKitRooms.end() && !it->second.fx.empty();
}

float cHDRenderer::kitRand() {
    mKitSeed = mKitSeed * 1664525u + 1013904223u;
    return (mKitSeed >> 8) / 16777216.0f;
}

// smooth pseudo-random flicker in 0..1
static float kitNoise(float t, float seed) {
    return 0.5f + 0.25f * std::sin(t * 7.3f + seed * 3.1f) + 0.15f * std::sin(t * 13.7f + seed * 1.7f)
                + 0.10f * std::sin(t * 23.1f + seed * 5.3f);
}

bool cHDRenderer::kitDraw(int S) {
    if (mKitKey.empty()) return false;
    auto it = mKitRooms.find(mKitKey);
    if (it == mKitRooms.end()) return false;
    const sKitRoom &room = it->second;
    const int ox = KIT_X * S, oy = KIT_Y * S, W = 320 * S, H = 200 * S;

    // --- static part, composed once per room (and per scale) ---------------------------------
    std::ostringstream ck; ck << mKitKey << "@" << S << "#" << mKitColour << "/" << mBackdropDim;
    if (!mKitTex || mKitCacheKey != ck.str()) {
        sTexture *tile = textureGet(room.wall, (int)std::lround(room.wallW * S), (int)std::lround(room.wallH * S), -1);
        if (!tile) return false;
        for (int y = 0; y < H; y += tile->h)
            for (int x = 0; x < W; x += tile->w)
                blit(tile, ox + x, oy + y);
        for (const auto &p : room.pieces)
            if (sTexture *t = textureGet(p.name, (int)std::lround(p.w * S), (int)std::lround(p.h * S), -1))
                blit(t, ox + (int)std::lround(p.x * S), oy + (int)std::lround(p.y * S));
        // backdrop brightness (sfondo_luminosita) and a light veil of the room colour
        const float veil = KIT_VEIL;
        const float vr = gKitPal[mKitColour][0] * veil, vg = gKitPal[mKitColour][1] * veil, vb = gKitPal[mKitColour][2] * veil;
        if (!mKitTex) mKitTex = new sTexture();
        mKitTex->w = W; mKitTex->h = H;
        mKitTex->px.assign((size_t)W * H, 0xFF000000u);
        for (int y = 0; y < H; ++y) {
            if (oy + y < 0 || oy + y >= mFrameH) continue;
            for (int x = 0; x < W; ++x) {
                if (ox + x < 0 || ox + x >= mFrameW) continue;
                uint32_t d = mFrame[(size_t)(oy + y) * mFrameW + ox + x];
                float r = ((d >> 16) & 255) * (1 - veil) + vr, g = ((d >> 8) & 255) * (1 - veil) + vg,
                      b = (d & 255) * (1 - veil) + vb;
                r *= mBackdropDim; g *= mBackdropDim; b *= mBackdropDim;
                mKitTex->px[(size_t)y * W + x] = 0xFF000000u | ((uint32_t)r << 16) | ((uint32_t)g << 8) | (uint32_t)b;
            }
        }
        mKitCacheKey = ck.str();
    }
    // (0.72.0) gpu mode: the graphics card draws this picture (present()), the frame stays
    // transparent over it; otherwise it is copied row by row (it is opaque)
    if (mGpuFrame) {
        for (int y = 0; y < H; ++y)
            if (oy + y >= 0 && oy + y < mFrameH)
                std::fill(&mFrame[(size_t)(oy + y) * mFrameW + std::max(0, ox)], &mFrame[(size_t)(oy + y) * mFrameW + std::min(mFrameW, ox + W)], 0u);
        mGpuBgShown = true;
    } else
        for (int y = 0; y < H; ++y)
            if (oy + y >= 0 && oy + y < mFrameH && ox >= 0 && ox + W <= mFrameW)
                memcpy(&mFrame[(size_t)(oy + y) * mFrameW + ox], &mKitTex->px[(size_t)y * W], W * sizeof(uint32_t));

    // --- effects ----------------------------------------------------------------------------
    const uint32_t now = SDL_GetTicks();
    const float t = now / 1000.0f;
    if (mKitNext.size() != room.fx.size()) {
        mKitNext.assign(room.fx.size(), 0);
        mKitStart.assign(room.fx.size(), 0);
        mKitSeed ^= now * 2654435761u;              // a different sequence at every visit
        mKitLastEvent = 0;
        for (size_t i = 0; i < room.fx.size(); ++i)
            mKitNext[i] = now + (uint32_t)((room.fx[i].minS * 0.5f + kitRand() * room.fx[i].maxS) * 1000.0f);
    }
    for (size_t i = 0; i < room.fx.size(); ++i) {
        const sKitFx &e = room.fx[i];
        const float seed = (float)i * 1.37f;
        if (e.type == 3) {                          // additive light
            float k = e.strength * (1.0f - e.flicker * (1.0f - kitNoise(t, seed)));
            int cx = ox + (int)(e.x * S), cy = oy + (int)(e.y * S), R = (int)(e.size * S);
            float cr = ((e.rgb >> 16) & 255) * k, cg = ((e.rgb >> 8) & 255) * k, cb = (e.rgb & 255) * k;
            for (int y = std::max(0, cy - R); y < std::min(mFrameH, cy + R); ++y)
                for (int x = std::max(0, cx - R); x < std::min(mFrameW, cx + R); ++x) {
                    float d2 = (float)((x - cx) * (x - cx) + (y - cy) * (y - cy)) / (float)(R * R);
                    if (d2 >= 1) continue;
                    float f = (1 - d2) * (1 - d2);
                    uint32_t &p = mFrame[(size_t)y * mFrameW + x];
                    uint32_t r = std::min(255u, ((p >> 16) & 255) + (uint32_t)(cr * f));
                    uint32_t g = std::min(255u, ((p >> 8) & 255) + (uint32_t)(cg * f));
                    uint32_t b = std::min(255u, (p & 255) + (uint32_t)(cb * f));
                    p = (p & 0xFF000000u) | (r << 16) | (g << 8) | b;      // (0.72.0) light adds, coverage unchanged
                }
        } else if (e.type == 1) {                   // flame: teardrop that sways and flickers
            float fl = kitNoise(t * 1.6f, seed);
            float hgt = e.size * (2.6f + 0.8f * fl) * S, wid = e.size * 1.15f * S;
            float bx = ox + e.x * S, by = oy + e.y * S;
            float sway = std::sin(t * 6.0f + seed) * 0.35f * e.size * S;
            for (int y = (int)(by - hgt - 1); y <= (int)by; ++y)
                for (int x = (int)(bx - wid - S); x <= (int)(bx + wid + S); ++x) {
                    float v = (by - y) / hgt;                    // 0 at the base, 1 at the tip
                    if (v < 0 || v > 1) continue;
                    float cx = bx + sway * v * v;
                    float half = wid * 0.5f * std::sqrt(std::max(0.0f, std::sin(3.14159f * std::min(1.0f, v * 1.25f + 0.1f)))) * (1 - v * 0.55f);
                    float u = std::fabs(x + 0.5f - cx) / std::max(0.5f, half);
                    if (u > 1.25f) continue;
                    float a = std::min(1.0f, (1.25f - u) * 2.0f) * (v > 0.85f ? (1 - v) / 0.15f : 1.0f);
                    float core = std::max(0.0f, 1 - u * 1.3f) * std::max(0.0f, 1 - v * 1.4f);
                    uint32_t rgb;
                    if (e.blue) rgb = core > 0.35f ? 0xC8F0FF : (v < 0.4f ? 0x3C78FF : 0x5AA0FF);
                    else rgb = core > 0.35f ? 0xFFFBE0 : (v > 0.55f ? 0xFF8A20 : 0xFFC048);
                    blendPixel(x, y, rgb, a * (e.blue ? 0.75f : 0.95f));
                }
        } else if (e.type == 2) {                   // bubbles rising in a liquid
            for (int b = 0; b < e.n; ++b) {
                float period = 1.3f + 0.41f * b;
                float ph = std::fmod(t / period + b * 0.37f, 1.0f);
                float fx = std::fmod(b * 0.618f + 0.2f, 1.0f) * 0.8f + 0.1f;
                float x = ox + (e.x + e.w * fx + std::sin(t * 3 + b) * 0.25f) * S;
                float y = oy + (e.y + e.h * (1 - ph)) * S;
                float r = (0.28f + 0.12f * (b % 2)) * S;
                uint32_t lite = 0xFF000000u | e.rgb;
                for (int yy = (int)(y - r - 1); yy <= (int)(y + r + 1); ++yy)
                    for (int xx = (int)(x - r - 1); xx <= (int)(x + r + 1); ++xx) {
                        float d = std::sqrt((xx + 0.5f - x) * (xx + 0.5f - x) + (yy + 0.5f - y) * (yy + 0.5f - y));
                        if (d > r + 0.5f) continue;
                        float ring = std::max(0.0f, 1 - std::fabs(d - r * 0.8f) / (r * 0.45f + 0.5f));
                        float a = (0.25f + 0.6f * ring) * std::min(1.0f, ph * 6) * std::min(1.0f, (1 - ph) * 8);
                        blendPixel(xx, yy, lite & 0xFFFFFFu, a);
                    }
            }
        } else if (e.type == 4) {                   // random event: frames played now and then
            // (0.70.0) the crypt's water drops go on their own, apart from the other events
            const bool free = e.name.compare(0, 7, "goccia_") == 0;
            if (mKitStart[i] == 0 && now >= mKitNext[i]) {
                // two events never together: one waits at least 2 s after the end of another
                if (free)
                    mKitStart[i] = now;
                else if (mKitLastEvent && e.maxS > 0 && (int32_t)(now - (mKitLastEvent + 2000)) < 0)
                    mKitNext[i] = mKitLastEvent + 2000 + (uint32_t)(kitRand() * 5000.0f);
                else {
                    mKitStart[i] = now;
                    if (e.maxS > 0) mKitLastEvent = now + (uint32_t)(e.frames * 1000.0f / std::max(1.0f, (float)e.fps));
                }
            }
            if (mKitStart[i]) {
                int f = (int)((now - mKitStart[i]) / 1000.0f * e.fps);
                if (e.maxS <= 0) f %= std::max(1, e.frames);      // MIN = MAX = 0: endless loop
                if (f >= e.frames) {
                    mKitStart[i] = 0;
                    mKitNext[i] = now + (uint32_t)((e.minS + kitRand() * (e.maxS - e.minS)) * 1000.0f);
                } else {
                    std::ostringstream n; n << e.name << "_f" << (f + 1);
                    if (sTexture *tx = textureGet(n.str(), (int)std::lround(e.w * S), (int)std::lround(e.h * S), -1)) {
                        // the frame covers the static picture: same veil and brightness as the backdrop
                        sTexture tmp = *tx;
                        for (auto &p : tmp.px) {
                            uint32_t a = p >> 24;
                            if (!a) continue;
                            float k = a / 255.0f;
                            uint32_t r = (uint32_t)((((p >> 16) & 255) * (1 - KIT_VEIL) + gKitPal[mKitColour][0] * KIT_VEIL * k) * mBackdropDim);
                            uint32_t g = (uint32_t)((((p >> 8) & 255) * (1 - KIT_VEIL) + gKitPal[mKitColour][1] * KIT_VEIL * k) * mBackdropDim);
                            uint32_t b = (uint32_t)(((p & 255) * (1 - KIT_VEIL) + gKitPal[mKitColour][2] * KIT_VEIL * k) * mBackdropDim);
                            p = (a << 24) | (std::min(r, 255u) << 16) | (std::min(g, 255u) << 8) | std::min(b, 255u);
                        }
                        blit(&tmp, ox + (int)std::lround(e.x * S), oy + (int)std::lround(e.y * S));
                    }
                }
            }
        }
    }
    return true;
}
