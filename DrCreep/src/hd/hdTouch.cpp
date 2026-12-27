/*
 *  The Castles of Dr. Creep - HD Edition
 *  Touch controls (Android), see hdTouch.h
 */
#include "stdafx.h"
#include "creep.h"
#include "playerInput.h"
#include "hdTouch.h"
#include "hdLang.h"
#include "hdRenderer.h"
#define STB_TRUETYPE_IMPLEMENTATION
#define STBTT_STATIC
#include "stb_truetype.h"

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <fstream>

// widest game picture: a room without its margins (0.78.3, cHDRenderer::touchCrop)
static const float kGameAspect = 322.0f / 205.0f;

void cHDTouch::init() {
#ifdef __ANDROID__
    mEnabled = true;
#else
    mEnabled = getenv("DRCREEP_TOUCH") != nullptr;
    if (mEnabled)
        SDL_SetHint(SDL_HINT_MOUSE_TOUCH_EVENTS, "1");      // test on a PC: the mouse is a finger
#endif
    if (!mEnabled)
        return;
    SDL_SetHint(SDL_HINT_TOUCH_MOUSE_EVENTS, "0");          // no synthetic mouse clicks from fingers
    SDL_SetHint(SDL_HINT_ANDROID_TRAP_BACK_BUTTON, "1");    // Back arrives as a key (AC_BACK)
    SDL_SetHint(SDL_HINT_ORIENTATIONS, "LandscapeLeft LandscapeRight");
    mRawLock = SDL_CreateMutex();
    SDL_AddEventWatch(rawWatch, this);                      // before the renderer's own watch

    std::ifstream f("data/hd/font/JosefinSans-SemiBold.ttf", std::ios::binary);
    if (f.good()) {
        mFontData.assign(std::istreambuf_iterator<char>(f), std::istreambuf_iterator<char>());
        mFontInfo.assign(sizeof(stbtt_fontinfo), 0);
        stbtt_fontinfo *fi = (stbtt_fontinfo *)mFontInfo.data();
        mFontOk = stbtt_InitFont(fi, mFontData.data(), stbtt_GetFontOffsetForIndex(mFontData.data(), 0)) != 0;
    }
}

// Where everything goes for an output of pW x pH pixels
void cHDTouch::layout(int pW, int pH) {
    if (pW == mOutW && pH == mOutH)
        return;
    mOutW = pW; mOutH = pH;
    const float W = (float)pW, H = (float)pH;
    const float gw = std::min(W, H * kGameAspect);
    const float b = (W - gw) / 2;                      // width of each side bar
    mOverGame = b < 0.2f * H;
    float padR;
    if (!mOverGame) {
        padR = std::min(0.45f * b, 0.21f * H);
        const float lx = b / 2, rx = W - b / 2, br = padR * 0.74f;   // (0.78.3) one big Action
        mPad    = { lx, H * 0.70f, padR };
        mBtn[0] = { rx, H * 0.74f, br };                                // action
        mBtn[1] = { rx, H * 0.76f - br * 2.6f, 0 };                     // door: none (0.78.3)
        mBtn[2] = { lx, H * 0.11f, padR * 0.4f };                       // menu
        mBtn[3] = { rx, H * 0.11f, padR * 0.4f };                       // back
    } else {
        padR = 0.17f * H;
        const float br = padR * 0.56f;
        mPad    = { padR * 1.25f, H - padR * 1.3f, padR };
        mBtn[0] = { W - br * 1.6f, H - br * 1.7f, br };
        mBtn[1] = { W - br * 1.6f, H - br * 4.3f, 0 };
        mBtn[2] = { padR * 0.6f, padR * 0.6f, padR * 0.36f };
        mBtn[3] = { W - padR * 0.6f, padR * 0.6f, padR * 0.36f };
    }
    texturesFree();
}

int cHDTouch::hit(float pX, float pY) const {
    for (int i = 0; i < 4; ++i) {
        if (mBtn[i].r <= 0) continue;                   // (0.78.3) no Door button: the pad's up enters
        const float dx = pX - mBtn[i].x, dy = pY - mBtn[i].y, r = mBtn[i].r * 1.3f;
        if (dx * dx + dy * dy <= r * r)
            return 1 + i;
    }
    const float dx = pX - mPad.x, dy = pY - mPad.y, r = mPad.r * 1.35f;
    if (dx * dx + dy * dy <= r * r)
        return 0;
    return -1;
}

SDL_Scancode cHDTouch::keyCode(const std::string &key) {
    if (key == "Esc") return SDL_SCANCODE_ESCAPE;
    if (key == "Action") return SDL_SCANCODE_SPACE;
    if (key.size() >= 2 && key[0] == 'F' && isdigit((unsigned char)key[1])) {
        const int n = atoi(key.c_str() + 1);
        if (n >= 1 && n <= 12) return (SDL_Scancode)(SDL_SCANCODE_F1 + n - 1);
    }
    return SDL_SCANCODE_UNKNOWN;
}

// a key pressed now and released a few frames later (draw)
void cHDTouch::keyTap(SDL_Scancode code) {
    SDL_Event k = {};
    k.type = SDL_KEYDOWN; k.key.state = SDL_PRESSED; k.key.keysym.scancode = code;
    SDL_PushEvent(&k);
    mKeyUp = code;
    mKeyUpTicks = SDL_GetTicks() + 120;
}

int SDLCALL cHDTouch::rawWatch(void *pUser, SDL_Event *pEvent) {
    if (pEvent->type == SDL_FINGERDOWN || pEvent->type == SDL_FINGERUP || pEvent->type == SDL_FINGERMOTION) {
        cHDTouch *t = (cHDTouch *)pUser;
        SDL_LockMutex(t->mRawLock);
        if (t->mRaw.size() < 256)
            t->mRaw.push_back({ pEvent->type, pEvent->tfinger.fingerId, pEvent->tfinger.x, pEvent->tfinger.y });
        SDL_UnlockMutex(t->mRawLock);
    }
    return 1;
}

void cHDTouch::rawPump() {
    std::vector<sRaw> raw;
    SDL_LockMutex(mRawLock);
    raw.swap(mRaw);
    SDL_UnlockMutex(mRawLock);
    for (const sRaw &r : raw)
        finger(r);
}

void cHDTouch::event(const SDL_Event &pEvent) {
    if (!mEnabled)
        return;
    if (pEvent.type != SDL_FINGERDOWN && pEvent.type != SDL_FINGERUP && pEvent.type != SDL_FINGERMOTION)
        return;
    rawPump();                      // the raw copies of this event and of those before it
}

void cHDTouch::finger(const sRaw &e) {
    if (!mOutW)
        return;
    const float x = e.x * mOutW, y = e.y * mOutH;          // window 0..1 -> output pixels
    if (e.type == SDL_FINGERDOWN) {
        for (const sChip &c : mChips)                   // (0.78.3) a hint bar entry at the side
            if (x >= c.x0 && x <= c.x1 && y >= c.y0 && y <= c.y1) {
                const SDL_Scancode code = keyCode(c.key);
                if (code != SDL_SCANCODE_UNKNOWN) keyTap(code);
                mFingers[e.id] = { x, y, -2 };
                return;
            }
        const int t = hit(x, y);
        mFingers[e.id] = { x, y, t };
        if (t == -1) {                                  // a tap on the picture
            // position in the game's logical area, for the chips of the hint bar
            int lw = 366, lh = 272;
            if (mRenderer) {
                int w = 0, h = 0;
                SDL_RenderGetLogicalSize(mRenderer, &w, &h);
                if (w > 0 && h > 0) { lw = w; lh = h; }
            }
            const float sc = std::min(mOutW / (float)lw, mOutH / (float)lh);
            const float ox = (mOutW - lw * sc) / 2, oy = (mOutH - lh * sc) / 2;
            // on a chip of the hint bar (F1 Castles, F2 Options...): that key
            const std::string key = cHDRenderer::get().hintHit((x - ox) / (lw * sc), (y - oy) / (lh * sc));
            const SDL_Scancode code = keyCode(key);
            if (code != SDL_SCANCODE_UNKNOWN) {
                keyTap(code);
            } else {                                    // anywhere else: any key
                cPlayerInput *in = g_Creep.inputGet();
                if (in) in->touchKey(cPlayerInput::eTouchTap);
            }
        }
    } else if (e.type == SDL_FINGERMOTION) {
        auto it = mFingers.find(e.id);
        if (it != mFingers.end()) { it->second.x = x; it->second.y = y; }
    } else
        mFingers.erase(e.id);
    update();
}

void cHDTouch::update() {
    bool s[B_COUNT] = {};
    for (auto &f : mFingers) {
        const sFinger &fi = f.second;
        if (fi.target == 0) {
            const float dx = fi.x - mPad.x, dy = fi.y - mPad.y, d = std::sqrt(dx * dx + dy * dy);
            if (d < mPad.r * 0.22f)
                continue;                               // dead centre
            s[B_LEFT]  |= dx < -0.4f * d;
            s[B_RIGHT] |= dx >  0.4f * d;
            s[B_UP]    |= dy < -0.4f * d;
            s[B_DOWN]  |= dy >  0.4f * d;
        } else if (fi.target >= 1) {
            const sCircle &c = mBtn[fi.target - 1];
            const float dx = fi.x - c.x, dy = fi.y - c.y, r = c.r * 1.8f;
            if (dx * dx + dy * dy <= r * r)             // still on it (sliding off releases)
                s[B_ACTION + fi.target - 1] = true;
        }
    }
    // a quick tap on Action or Door stays pressed ~100 ms, so the game sees it in a frame
    const uint32_t now = SDL_GetTicks();
    mHoldPending = false;
    for (int i = 0; i < B_COUNT; ++i)
        if (!s[i] && mState[i] && now - mPressT[i] < 100) { s[i] = true; mHoldPending = true; }
    cPlayerInput *in = g_Creep.inputGet();
    for (int i = 0; i < B_COUNT; ++i) {
        if (s[i] == mState[i])
            continue;
        mState[i] = s[i];
        if (s[i]) mPressT[i] = now;
        if (!in)
            continue;
        if (i == B_MENU || i == B_BACK) {
            if (s[i]) in->touchKey(i == B_MENU ? cPlayerInput::eTouchMenu : cPlayerInput::eTouchBack);
        } else
            in->touchSet(s[B_LEFT], s[B_RIGHT], s[B_UP], s[B_DOWN], s[B_ACTION], s[B_DOOR], i);
    }
}

// ---------------------------------------------------------------------------------------------
// Drawing

cHDTouch::sTex cHDTouch::circleTex(SDL_Renderer *pRenderer, int pR, uint32_t pFill, float pFillA, uint32_t pRing,
                                   const std::string &pText, int pTextPx) {
    sTex t;
    const int S = pR * 2 + 4;
    std::vector<uint32_t> px((size_t)S * S, 0);
    const float c = S / 2.0f, ring = std::max(2.0f, pR * 0.07f);
    auto put = [&](int x, int y, uint32_t rgb, float a) {
        if (a <= 0 || x < 0 || y < 0 || x >= S || y >= S) return;
        uint32_t &d = px[(size_t)y * S + x];
        const float da = (d >> 24) / 255.0f, oa = a + da * (1 - a);
        auto ch = [&](int sh) {
            const float s = ((rgb >> sh) & 255), dd = ((d >> sh) & 255);
            return (uint32_t)std::lround(oa > 0 ? (s * a + dd * da * (1 - a)) / oa : 0);
        };
        d = ((uint32_t)std::lround(oa * 255) << 24) | (ch(16) << 16) | (ch(8) << 8) | ch(0);
    };
    for (int y = 0; y < S; ++y)
        for (int x = 0; x < S; ++x) {
            const float d = std::sqrt((x + 0.5f - c) * (x + 0.5f - c) + (y + 0.5f - c) * (y + 0.5f - c));
            const float inside = std::min(1.0f, std::max(0.0f, pR - d + 0.5f));
            if (inside <= 0) continue;
            const float shade = 1.0f - 0.25f * (y - (c - pR)) / (2.0f * pR);     // lit from above
            uint32_t f = pFill;
            const uint32_t r = (uint32_t)(((f >> 16) & 255) * shade), g = (uint32_t)(((f >> 8) & 255) * shade), b = (uint32_t)((f & 255) * shade);
            put(x, y, (r << 16) | (g << 8) | b, pFillA * inside);
            const float rr = std::min(1.0f, std::max(0.0f, ring - std::fabs(d - (pR - ring / 2)) + 0.5f));
            put(x, y, pRing, rr * inside);
        }
    if (!pText.empty() && mFontOk) {
        stbtt_fontinfo *fi = (stbtt_fontinfo *)mFontInfo.data();
        const std::string text = hdLang::T(pText);
        int px2 = pTextPx;
        float sc = stbtt_ScaleForPixelHeight(fi, (float)px2), w = 0;
        auto width = [&]() {
            w = 0;
            for (unsigned char ch : text) { int adv, lsb; stbtt_GetCodepointHMetrics(fi, ch, &adv, &lsb); w += adv * sc; }
        };
        width();
        while (w > pR * 1.7f && px2 > 6) { --px2; sc = stbtt_ScaleForPixelHeight(fi, (float)px2); width(); }
        int asc, desc, gap; stbtt_GetFontVMetrics(fi, &asc, &desc, &gap);
        float x = c - w / 2;
        const int base = (int)std::lround(c + (asc + desc) * sc / 2);
        for (unsigned char ch : text) {
            int adv, lsb, gw, gh, xo, yo;
            stbtt_GetCodepointHMetrics(fi, ch, &adv, &lsb);
            unsigned char *bm = stbtt_GetCodepointBitmap(fi, sc, sc, ch, &gw, &gh, &xo, &yo);
            if (bm) {
                for (int yy = 0; yy < gh; ++yy)
                    for (int xx = 0; xx < gw; ++xx)
                        put((int)std::lround(x) + xo + xx, base + yo + yy, pRing, bm[yy * gw + xx] / 255.0f);
                stbtt_FreeBitmap(bm, nullptr);
            }
            x += adv * sc;
        }
    }
    SDL_Surface *s = SDL_CreateRGBSurfaceWithFormatFrom(px.data(), S, S, 32, S * 4, SDL_PIXELFORMAT_ARGB8888);
    if (s) {
        t.tex = SDL_CreateTextureFromSurface(pRenderer, s);
        SDL_FreeSurface(s);
        if (t.tex) SDL_SetTextureBlendMode(t.tex, SDL_BLENDMODE_BLEND);
        t.w = t.h = S;
    }
    return t;
}

// (0.78.3) A rounded button pW x pH with its text
cHDTouch::sTex cHDTouch::pillTex(SDL_Renderer *pRenderer, int pW, int pH, uint32_t pFill, uint32_t pRing, uint32_t pInk,
                                 const std::string &pText) {
    sTex t;
    std::vector<uint32_t> px((size_t)pW * pH, 0);
    const float R = pH / 2.0f - 1, ring = std::max(2.0f, pH * 0.05f), half = pW / 2.0f - pH / 2.0f;
    auto put = [&](int x, int y, uint32_t rgb, float a) {
        if (a <= 0 || x < 0 || y < 0 || x >= pW || y >= pH) return;
        uint32_t &d = px[(size_t)y * pW + x];
        const float da = (d >> 24) / 255.0f, oa = a + da * (1 - a);
        auto ch = [&](int sh) {
            const float s = ((rgb >> sh) & 255), dd = ((d >> sh) & 255);
            return (uint32_t)std::lround(oa > 0 ? (s * a + dd * da * (1 - a)) / oa : 0);
        };
        d = ((uint32_t)std::lround(oa * 255) << 24) | (ch(16) << 16) | (ch(8) << 8) | ch(0);
    };
    for (int y = 0; y < pH; ++y)
        for (int x = 0; x < pW; ++x) {
            const float dx = std::max(0.0f, std::fabs(x + 0.5f - pW / 2.0f) - half), dy = y + 0.5f - pH / 2.0f;
            const float d = std::sqrt(dx * dx + dy * dy);
            const float inside = std::min(1.0f, std::max(0.0f, R - d + 0.5f));
            if (inside <= 0) continue;
            const float shade = 1.0f - 0.25f * y / (float)pH;
            const uint32_t r = (uint32_t)(((pFill >> 16) & 255) * shade), g = (uint32_t)(((pFill >> 8) & 255) * shade), b = (uint32_t)((pFill & 255) * shade);
            put(x, y, (r << 16) | (g << 8) | b, 0.85f * inside);
            const float rr = std::min(1.0f, std::max(0.0f, ring - std::fabs(d - (R - ring / 2)) + 0.5f));
            put(x, y, pRing, rr * inside);
        }
    if (!pText.empty() && mFontOk) {
        stbtt_fontinfo *fi = (stbtt_fontinfo *)mFontInfo.data();
        const std::string text = hdLang::T(pText);
        int px2 = (int)(pH * 0.46f);
        float sc = stbtt_ScaleForPixelHeight(fi, (float)px2), w = 0;
        auto width = [&]() {
            w = 0;
            for (unsigned char ch : text) { int adv, lsb; stbtt_GetCodepointHMetrics(fi, ch, &adv, &lsb); w += adv * sc; }
        };
        width();
        while (w > pW - pH * 0.6f && px2 > 6) { --px2; sc = stbtt_ScaleForPixelHeight(fi, (float)px2); width(); }
        int asc, desc, gap; stbtt_GetFontVMetrics(fi, &asc, &desc, &gap);
        float x = pW / 2.0f - w / 2;
        const int base = (int)std::lround(pH / 2.0f + (asc + desc) * sc / 2);
        for (unsigned char ch : text) {
            int adv, lsb, gw, gh, xo, yo;
            stbtt_GetCodepointHMetrics(fi, ch, &adv, &lsb);
            unsigned char *bm = stbtt_GetCodepointBitmap(fi, sc, sc, ch, &gw, &gh, &xo, &yo);
            if (bm) {
                for (int yy = 0; yy < gh; ++yy)
                    for (int xx = 0; xx < gw; ++xx)
                        put((int)std::lround(x) + xo + xx, base + yo + yy, pInk, bm[yy * gw + xx] / 255.0f);
                stbtt_FreeBitmap(bm, nullptr);
            }
            x += adv * sc;
        }
    }
    SDL_Surface *s = SDL_CreateRGBSurfaceWithFormatFrom(px.data(), pW, pH, 32, pW * 4, SDL_PIXELFORMAT_ARGB8888);
    if (s) {
        t.tex = SDL_CreateTextureFromSurface(pRenderer, s);
        SDL_FreeSurface(s);
        if (t.tex) SDL_SetTextureBlendMode(t.tex, SDL_BLENDMODE_BLEND);
        t.w = pW; t.h = pH;
    }
    return t;
}

// (0.78.3, user) The hint bar's entries (Castles, Options... / Continue, End game...) as a column
// of buttons in each side bar: the first half on the left between Menu and the pad, the rest on
// the right between Back and Action
void cHDTouch::chipsDraw(SDL_Renderer *pRenderer) {
    mChips.clear();
    const std::vector<cHDRenderer::sTouchChip> &chips = cHDRenderer::get().touchChips();
    if (chips.empty() || mOverGame)
        return;
    const float W = (float)mOutW, H = (float)mOutH;
    const float b = (W - std::min(W, H * kGameAspect)) / 2;
    const size_t nl = (chips.size() + 1) / 2;
    const float g = H * 0.025f;
    struct Zone { float x, y0, y1; } zones[2] = {
        { b / 2,     mBtn[2].y + mBtn[2].r + g, mPad.y - mPad.r - g },
        { W - b / 2, mBtn[3].y + mBtn[3].r + g, mBtn[0].y - mBtn[0].r - g },
    };
    const float cw = std::floor(std::min(b * 0.86f, H * 0.34f));
    for (int z = 0; z < 2; ++z) {
        const size_t first = z ? nl : 0, n = z ? chips.size() - nl : nl;
        if (!n) continue;
        const Zone &zn = zones[z];
        const float step = (zn.y1 - zn.y0) / n;
        const float ch = std::floor(std::min(step - g * 0.5f, H * 0.085f));
        if (ch < 12) continue;
        for (size_t i = 0; i < n; ++i) {
            const cHDRenderer::sTouchChip &c = chips[first + i];
            const float cy = zn.y0 + step * (i + 0.5f);
            const std::string id = c.text + (c.lit ? "|1|" : "|0|") + std::to_string((int)cw) + "x" + std::to_string((int)ch)
                                 + (hdLang::italian() ? "it" : "");
            auto it = mChipTex.find(id);
            if (it == mChipTex.end())
                it = mChipTex.emplace(id, pillTex(pRenderer, (int)cw, (int)ch, c.lit ? 0x1E4A26u : 0x2A2433u,
                                                  c.lit ? 0x9CF09Cu : 0xC9A24Au, c.lit ? 0xFFFFFFu : 0xEDE3CCu, c.text)).first;
            const sTex &t = it->second;
            SDL_Rect d = { (int)std::lround(zn.x - cw / 2), (int)std::lround(cy - ch / 2), t.w, t.h };
            if (t.tex) { SDL_SetTextureAlphaMod(t.tex, 235); SDL_RenderCopy(pRenderer, t.tex, nullptr, &d); }
            mChips.push_back({ zn.x - cw / 2 - g * 0.3f, cy - step / 2, zn.x + cw / 2 + g * 0.3f, cy + step / 2, c.key });
        }
    }
}

// An arrow pointing right, pS x pS
cHDTouch::sTex cHDTouch::arrowTex(SDL_Renderer *pRenderer, int pS, float pA) {
    sTex t;
    std::vector<uint32_t> px((size_t)pS * pS, 0);
    const int SS = 4;                                    // supersampling
    for (int y = 0; y < pS; ++y)
        for (int x = 0; x < pS; ++x) {
            int n = 0;
            for (int sy = 0; sy < SS; ++sy)
                for (int sx = 0; sx < SS; ++sx) {
                    const float u = (x + (sx + 0.5f) / SS) / pS, v = (y + (sy + 0.5f) / SS) / pS;
                    // triangle (0.2,0.1) (0.2,0.9) (0.9,0.5)
                    if (u >= 0.2f && std::fabs(v - 0.5f) <= 0.4f * (0.9f - u) / 0.7f) ++n;
                }
            if (n) px[(size_t)y * pS + x] = ((uint32_t)std::lround(255.0f * pA * n / (SS * SS)) << 24) | 0xF0E6D2u;
        }
    SDL_Surface *s = SDL_CreateRGBSurfaceWithFormatFrom(px.data(), pS, pS, 32, pS * 4, SDL_PIXELFORMAT_ARGB8888);
    if (s) {
        t.tex = SDL_CreateTextureFromSurface(pRenderer, s);
        SDL_FreeSurface(s);
        if (t.tex) SDL_SetTextureBlendMode(t.tex, SDL_BLENDMODE_BLEND);
        t.w = t.h = pS;
    }
    return t;
}

void cHDTouch::texturesFree() {
    sTex *all[] = { &mBase, &mBaseOn, &mArrow, &mArrowOn, &mLabel[0], &mLabel[1], &mLabel[2], &mLabel[3],
                    &mLabelOn[0], &mLabelOn[1], &mLabelOn[2], &mLabelOn[3] };
    for (sTex *t : all) {
        if (t->tex) SDL_DestroyTexture(t->tex);
        *t = sTex();
    }
    for (auto &c : mChipTex)
        if (c.second.tex) SDL_DestroyTexture(c.second.tex);
    mChipTex.clear();
    mTexSize = 0;
}

void cHDTouch::texturesMake(SDL_Renderer *pRenderer, int pPadR, int pBtnR) {
    texturesFree();
    mTexRenderer = pRenderer;
    const uint32_t gold = 0xC9A24Au, goldOn = 0xFFE08Au;
    mBase   = circleTex(pRenderer, pPadR, 0x2A2433u, 0.75f, gold, "", 0);
    mBaseOn = circleTex(pRenderer, pPadR, 0x3C3448u, 0.85f, goldOn, "", 0);
    const int as = std::max(8, (int)(pPadR * 0.42f));
    mArrow   = arrowTex(pRenderer, as, 0.75f);
    mArrowOn = arrowTex(pRenderer, as, 1.0f);
    static const char *names[4] = { "ACTION", "DOOR", "MENU", "BACK" };
    static const uint32_t fills[4] = { 0x2E5A2Eu, 0x5A3A22u, 0x2A2433u, 0x2A2433u };
    static const uint32_t fillsOn[4] = { 0x4C8C4Cu, 0x8C5A34u, 0x3C3448u, 0x3C3448u };
    for (int i = 0; i < 4; ++i) {
        if (mBtn[i].r <= 0) continue;
        const int r = (int)std::lround(mBtn[i].r);
        const int tpx = std::max(8, (int)(r * (i < 2 ? 0.42f : 0.48f)));
        mLabel[i]   = circleTex(pRenderer, r, fills[i], 0.8f, gold, names[i], tpx);
        mLabelOn[i] = circleTex(pRenderer, r, fillsOn[i], 0.95f, goldOn, names[i], tpx);
    }
    mTexSize = pPadR * 1000 + pBtnR + (hdLang::italian() ? 1 : 0) * 1000000;
}

void cHDTouch::draw(SDL_Renderer *pRenderer) {
    if (!mEnabled || !pRenderer)
        return;
    if (mHoldPending)
        update();                                        // release a quick tap once it has lasted
    if (mKeyUp != SDL_SCANCODE_UNKNOWN && SDL_TICKS_PASSED(SDL_GetTicks(), mKeyUpTicks)) {
        SDL_Event k = {};
        k.type = SDL_KEYUP; k.key.state = SDL_RELEASED; k.key.keysym.scancode = mKeyUp;
        SDL_PushEvent(&k);
        mKeyUp = SDL_SCANCODE_UNKNOWN;
    }
    int lw = 0, lh = 0;
    mRenderer = pRenderer;
    SDL_RenderGetLogicalSize(pRenderer, &lw, &lh);
    SDL_RenderSetLogicalSize(pRenderer, 0, 0);           // draw in output pixels, over the bars too
    SDL_RenderSetViewport(pRenderer, nullptr);
    int W = 0, H = 0;
    SDL_GetRendererOutputSize(pRenderer, &W, &H);
    layout(W, H);
    const int padR = (int)std::lround(mPad.r), btnR = (int)std::lround(mBtn[0].r);
    const int key = padR * 1000 + btnR + (hdLang::italian() ? 1 : 0) * 1000000;
    if (mTexSize != key || mTexRenderer != pRenderer)
        texturesMake(pRenderer, padR, btnR);
    const Uint8 alpha = mOverGame ? 120 : 235;
    auto blit = [&](const sTex &t, float cx, float cy, double angle = 0) {
        if (!t.tex) return;
        SDL_SetTextureAlphaMod(t.tex, alpha);
        SDL_Rect d = { (int)std::lround(cx - t.w / 2.0f), (int)std::lround(cy - t.h / 2.0f), t.w, t.h };
        SDL_RenderCopyEx(pRenderer, t.tex, nullptr, &d, angle, nullptr, SDL_FLIP_NONE);
    };
    const bool padOn = mState[B_LEFT] || mState[B_RIGHT] || mState[B_UP] || mState[B_DOWN];
    blit(padOn ? mBaseOn : mBase, mPad.x, mPad.y);
    const float off = mPad.r * 0.62f;
    blit(mState[B_RIGHT] ? mArrowOn : mArrow, mPad.x + off, mPad.y, 0);
    blit(mState[B_DOWN]  ? mArrowOn : mArrow, mPad.x, mPad.y + off, 90);
    blit(mState[B_LEFT]  ? mArrowOn : mArrow, mPad.x - off, mPad.y, 180);
    blit(mState[B_UP]    ? mArrowOn : mArrow, mPad.x, mPad.y - off, 270);
    for (int i = 0; i < 4; ++i)
        if (mBtn[i].r > 0)
            blit(mState[B_ACTION + i] ? mLabelOn[i] : mLabel[i], mBtn[i].x, mBtn[i].y);
    chipsDraw(pRenderer);
    SDL_RenderSetLogicalSize(pRenderer, lw, lh);
}
