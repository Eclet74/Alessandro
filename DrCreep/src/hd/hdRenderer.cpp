/*
 *  The Castles of Dr. Creep - HD renderer (see hdRenderer.h)
 */

#define STB_IMAGE_IMPLEMENTATION
#define STBI_ONLY_PNG
#include "stb_image.h"

#include "../stdafx.h"
#include "../vic-ii/sprite.h"
#include "../vic-ii/screen.h"
#include "hdRenderer.h"

#include <fstream>
#include <sstream>
#include <algorithm>
#include <cstring>
#include <cmath>

// Same palette as graphics/screenSurface.cpp
static const uint8_t gPal[16][3] = {
    {0x00,0x00,0x00},{0xFF,0xFF,0xFF},{0x68,0x37,0x2b},{0x70,0xa4,0xb2},
    {0x6f,0x3d,0x86},{0x58,0x8d,0x43},{0x35,0x28,0x79},{0xb8,0xc7,0x6f},
    {0x6f,0x4f,0x25},{0x43,0x39,0x00},{0x9a,0x67,0x59},{0x44,0x44,0x44},
    {0x6c,0x6c,0x6c},{0x9a,0xd2,0x84},{0x6c,0x5e,0xb5},{0x95,0x95,0x95}};

static inline uint32_t palColor(int c) {
    c &= 15;
    return 0xFF000000u | (gPal[c][0] << 16) | (gPal[c][1] << 8) | gPal[c][2];
}

// Bitmap position on the engine surface (cScreen::bitmapRefresh blits at 24,50)
static const int BMP_X = 24, BMP_Y = 50;

cHDRenderer &cHDRenderer::get() {
    static cHDRenderer sInstance;
    return sInstance;
}

bool cHDRenderer::init(SDL_Renderer *pRenderer, const std::string &pDataPath) {
    (void)pRenderer;
    mPath = pDataPath + "hd/";
    std::ifstream probe(mPath + "hd.txt");
    mEnabled = probe.good();
    if (!mEnabled)
        return false;
    probe.close();
    configLoad();
    mCover.assign(320 * 200, 0);
    return true;
}

// hd.txt:  "scala N" | "sfondo_luminosita F" | "tinta gfx|spr ID SLOT" | "luce gfx ID SLOT DX DY"   (# = comment)
void cHDRenderer::configLoad() {
    std::ifstream f(mPath + "hd.txt");
    std::string line;
    while (std::getline(f, line)) {
        size_t hash = line.find('#');
        if (hash != std::string::npos) line = line.substr(0, hash);
        std::istringstream ss(line);
        std::string key;
        if (!(ss >> key)) continue;
        if (key == "scala") {
            int s; if (ss >> s && s >= 1 && s <= 8) mScale = s;
        } else if (key == "sfondo_luminosita") {
            float v; if (ss >> v) mBackdropDim = std::max(0.0f, std::min(1.0f, v));
        } else if (key == "tinta") {
            std::string kind; int id, slot;
            if (ss >> kind >> id >> slot) {
                if (kind == "gfx") mTintGfx[id] = { slot };
                else if (kind == "spr") mTintSpr[id] = { slot };
            }
        } else if (key == "luce") {
            std::string kind; int id, slot, dx, dy;
            if (ss >> kind >> id >> slot >> dx >> dy && kind == "gfx")
                mLightGfx[id] = { slot, dx, dy };
        }
    }
}

// ---------------------------------------------------------------------------
// Textures
// ---------------------------------------------------------------------------
cHDRenderer::sTexture *cHDRenderer::loadScaled(const std::string &pFile, int pW, int pH) {
    int sw, sh, n;
    unsigned char *data = stbi_load(pFile.c_str(), &sw, &sh, &n, 4);
    if (!data)
        return nullptr;

    sTexture *tex = new sTexture();
    tex->w = pW; tex->h = pH;
    tex->px.resize((size_t)pW * pH);

    // Area-average resample in premultiplied space
    for (int ty = 0; ty < pH; ++ty) {
        int y0 = (int)((int64_t)ty * sh / pH), y1 = std::max(y0 + 1, (int)((int64_t)(ty + 1) * sh / pH));
        for (int tx = 0; tx < pW; ++tx) {
            int x0 = (int)((int64_t)tx * sw / pW), x1 = std::max(x0 + 1, (int)((int64_t)(tx + 1) * sw / pW));
            uint64_t r = 0, g = 0, b = 0, a = 0, cnt = 0;
            for (int y = y0; y < y1 && y < sh; ++y)
                for (int x = x0; x < x1 && x < sw; ++x) {
                    const unsigned char *p = data + ((size_t)y * sw + x) * 4;
                    r += p[0] * p[3]; g += p[1] * p[3]; b += p[2] * p[3]; a += p[3]; ++cnt;
                }
            if (!cnt) cnt = 1;
            uint32_t A = (uint32_t)(a / cnt);
            uint32_t R = (uint32_t)(r / cnt / 255), G = (uint32_t)(g / cnt / 255), B = (uint32_t)(b / cnt / 255);
            tex->px[(size_t)ty * pW + tx] = (A << 24) | (R << 16) | (G << 8) | B;
        }
    }
    stbi_image_free(data);
    return tex;
}

// Tint: neutral (grey) pixels take the C64 colour, saturated pixels keep their own colour
static void tintTexture(cHDRenderer::sTexture *pTex, int pColor) {
    float tr = gPal[pColor & 15][0] / 255.0f, tg = gPal[pColor & 15][1] / 255.0f, tb = gPal[pColor & 15][2] / 255.0f;
    // very dark C64 colours would make the object vanish: lift them a little
    float tl = 0.3f * tr + 0.59f * tg + 0.11f * tb;
    if (tl < 0.25f) { float k = 0.25f - tl; tr += k; tg += k; tb += k; }

    for (auto &p : pTex->px) {
        uint32_t a = p >> 24;
        if (!a) continue;
        float r = ((p >> 16) & 255) / (float)a, g = ((p >> 8) & 255) / (float)a, b = (p & 255) / (float)a;
        float mx = std::max(r, std::max(g, b)), mn = std::min(r, std::min(g, b));
        float sat = mx > 0.001f ? (mx - mn) / mx : 0.0f;
        if (sat > 0.30f) continue;
        float w = sat < 0.18f ? 1.0f : (0.30f - sat) / 0.12f;     // soft edge
        float lum = 0.3f * r + 0.59f * g + 0.11f * b;
        float k = std::min(1.0f, lum * 1.7f);
        float hi = std::max(0.0f, (lum - 0.72f) * 2.5f);            // keep specular highlights
        float nr = tr * k * (1 - hi) + hi, ng = tg * k * (1 - hi) + hi, nb = tb * k * (1 - hi) + hi;
        r = r * (1 - w) + nr * w; g = g * (1 - w) + ng * w; b = b * (1 - w) + nb * w;
        uint32_t R = (uint32_t)(std::min(1.0f, r) * a), G = (uint32_t)(std::min(1.0f, g) * a), B = (uint32_t)(std::min(1.0f, b) * a);
        p = (a << 24) | (R << 16) | (G << 8) | B;
    }
}

cHDRenderer::sTexture *cHDRenderer::textureGet(const std::string &pName, int pW, int pH, int pTint) {
    std::ostringstream key;
    key << pName << "@" << pW << "x" << pH << "#" << pTint;
    auto it = mTextures.find(key.str());
    if (it != mTextures.end())
        return it->second;
    if (mMissing.count(pName))
        return nullptr;

    sTexture *tex = loadScaled(mPath + pName + ".png", pW, pH);
    if (!tex) {
        mMissing[pName] = true;
        return nullptr;
    }
    if (pTint >= 0)
        tintTexture(tex, pTint);
    mTextures[key.str()] = tex;
    return tex;
}

// ---------------------------------------------------------------------------
// Stamps (images drawn by cCreep::screenDraw)
// ---------------------------------------------------------------------------
void cHDRenderer::stampsClear() {
    mStamps.clear();
    mHoles.clear();
}

static void stampFill(int pId, int pPosX, int pPosY, const uint8_t *pImage, int &w, int &h, int &cellX, int &py) {
    (void)pId;
    w = pImage[0];
    h = pImage[1];
    // Same arithmetic as screenDraw: X in units of 4 (one 8-pixel cell), Y >= $DC is above the screen
    cellX = (pPosX - 0x10) >> 2;
    py = pPosY >= 0xDC ? pPosY - 256 : pPosY;
}

void cHDRenderer::holeAdd(int pId, int pPosX, int pPosY, const uint8_t *pImage) {
    if (!mEnabled)
        return;
    sStamp s;
    s.id = pId;
    stampFill(pId, pPosX, pPosY, pImage, s.w, s.h, s.cellX, s.py);
    if (!s.w || !s.h)
        return;
    std::ostringstream name; name << "buco_" << pId;
    if (!textureGet(name.str(), s.w * 8 * mScale, s.h * mScale, -1))
        return;                                 // no HD hole: a plain erase
    s.bits.assign(pImage + 3, pImage + 3 + s.w * s.h);
    s.hole = true;
    s.seq = ++mSeq;
    mHoles.erase(std::remove_if(mHoles.begin(), mHoles.end(), [&](const sStamp &o) {
        return o.id == s.id && o.cellX == s.cellX && o.py == s.py; }), mHoles.end());
    mHoles.push_back(s);
    if (mHoles.size() > 200)
        mHoles.erase(mHoles.begin());
}

void cHDRenderer::stampAdd(int pId, int pPosX, int pPosY, const uint8_t *pImage) {
    if (!mEnabled)
        return;
    sStamp s;
    s.id = pId;
    s.w = pImage[0];
    s.h = pImage[1];
    if (!s.w || !s.h)
        return;
    // Same arithmetic as screenDraw: X in units of 4 (one 8-pixel cell), Y >= $DC is above the screen
    s.cellX = (pPosX - 0x10) >> 2;
    s.py = pPosY >= 0xDC ? pPosY - 256 : pPosY;
    s.bits.assign(pImage + 3, pImage + 3 + s.w * s.h);
    // an empty image (e.g. the pole piece drawn through a walkway) draws nothing: it must not
    // replace the image already at this place
    if (std::all_of(s.bits.begin(), s.bits.end(), [](uint8_t b) { return b == 0; }))
        return;
    int cellRows = ((s.h - 1) >> 3) + 1;
    s.screenColor = pImage[3 + s.w * s.h];
    s.colorRam = pImage[3 + s.w * s.h + s.w * cellRows];
    s.seq = ++mSeq;

    // A new image at the same place replaces the previous one (animation frames)
    mStamps.erase(std::remove_if(mStamps.begin(), mStamps.end(), [&](const sStamp &o) {
        return o.cellX == s.cellX && o.py == s.py; }), mStamps.end());
    mStamps.push_back(s);
    if (mStamps.size() > 400)
        mStamps.erase(mStamps.begin());
}

// A stamp is still on screen if every pixel bit it drew is still set in bitmap memory
bool cHDRenderer::stampValid(const sStamp &pStamp, const uint8_t *pBitmap) const {
    if (!pBitmap)
        return false;
    bool any = false;
    for (int r = 0; r < pStamp.h; ++r) {
        int y = pStamp.py + r;
        if (y < 0 || y >= 200) continue;
        for (int c = 0; c < pStamp.w; ++c) {
            int x = pStamp.cellX + c;
            if (x < 0 || x >= 40) continue;
            uint8_t b = pStamp.bits[r * pStamp.w + c];
            if (!b) continue;
            uint8_t m = pBitmap[(y >> 3) * 320 + x * 8 + (y & 7)];
            if (!mHoleMap.empty())
                m |= mHoleMap[y * 40 + x];
            if ((m & b) != b)
                return false;
            any = true;
        }
    }
    return any;
}

// ---------------------------------------------------------------------------
// Composition
// ---------------------------------------------------------------------------
void cHDRenderer::fillBlock(int pX, int pY, int pW, int pH, uint32_t pColor) {
    for (int y = std::max(0, pY); y < std::min(mFrameH, pY + pH); ++y) {
        uint32_t *row = &mFrame[(size_t)y * mFrameW];
        for (int x = std::max(0, pX); x < std::min(mFrameW, pX + pW); ++x)
            row[x] = pColor;
    }
}

// C64 pixels (colour index per pixel, 0 = none) drawn with anti-aliased, rounded edges and a
// soft drop shadow: used for the text of the intro screen
void cHDRenderer::smoothPixels(const std::vector<uint8_t> &pCol) {
    const int S = mScale;
    int x0 = 320, y0 = 200, x1 = -1, y1 = -1;
    for (int y = 0; y < 200; ++y)
        for (int x = 0; x < 320; ++x)
            if (pCol[y * 320 + x]) { x0 = std::min(x0, x); x1 = std::max(x1, x); y0 = std::min(y0, y); y1 = std::max(y1, y); }
    if (x1 < 0)
        return;
    auto occ = [&](int x, int y) -> float {
        if (x < 0 || y < 0 || x >= 320 || y >= 200) return 0.0f;
        return pCol[y * 320 + x] ? 1.0f : 0.0f;
    };
    auto sample = [&](float fx, float fy) -> float {      // bilinear occupancy
        int ix = (int)std::floor(fx), iy = (int)std::floor(fy);
        float tx = fx - ix, ty = fy - iy;
        return (occ(ix, iy) * (1 - tx) + occ(ix + 1, iy) * tx) * (1 - ty) +
               (occ(ix, iy + 1) * (1 - tx) + occ(ix + 1, iy + 1) * tx) * ty;
    };
    auto blend = [&](int ox, int oy, uint32_t rgb, float a) {
        if (a <= 0.0f || ox < 0 || oy < 0 || ox >= mFrameW || oy >= mFrameH) return;
        uint32_t &d = mFrame[(size_t)oy * mFrameW + ox];
        float ia = 1.0f - a;
        uint32_t r = (uint32_t)(((rgb >> 16) & 255) * a + ((d >> 16) & 255) * ia);
        uint32_t g = (uint32_t)(((rgb >> 8) & 255) * a + ((d >> 8) & 255) * ia);
        uint32_t b = (uint32_t)((rgb & 255) * a + (d & 255) * ia);
        d = 0xFF000000u | (r << 16) | (g << 8) | b;
    };
    const int sh = std::max(1, S / 2);
    for (int pass = 0; pass < 2; ++pass) {
        int off = pass == 0 ? sh : 0;
        for (int oy = (y0 - 1) * S; oy < (y1 + 2) * S; ++oy)
            for (int ox = (x0 - 1) * S; ox < (x1 + 2) * S; ++ox) {
                float fx = (ox - off + 0.5f) / S - 0.5f, fy = (oy - off + 0.5f) / S - 0.5f;
                float v = sample(fx, fy);
                if (v <= 0.30f) continue;
                float a = std::min(1.0f, std::max(0.0f, (v - 0.30f) / 0.30f));
                a = a * a * (3 - 2 * a);
                if (pass == 0) { blend((BMP_X * S) + ox, (BMP_Y * S) + oy, 0x000000u, a * 0.75f); continue; }
                int nx = std::min(319, std::max(0, (int)std::lround(fx))), ny = std::min(199, std::max(0, (int)std::lround(fy)));
                uint8_t c = pCol[ny * 320 + nx];
                if (!c) {                              // take the colour of an occupied neighbour
                    for (int k = 0; k < 4 && !c; ++k) {
                        int ax = nx + (k == 0) - (k == 1), ay = ny + (k == 2) - (k == 3);
                        if (ax >= 0 && ay >= 0 && ax < 320 && ay < 200) c = pCol[ay * 320 + ax];
                    }
                    if (!c) continue;
                }
                blend((BMP_X * S) + ox, (BMP_Y * S) + oy, palColor(c) & 0xFFFFFFu, a);
            }
    }
}

void cHDRenderer::blit(const sTexture *pTex, int pX, int pY, const uint8_t *pMask, int pMaskW) {
    (void)pMask; (void)pMaskW;
    for (int y = 0; y < pTex->h; ++y) {
        int dy = pY + y;
        if (dy < 0 || dy >= mFrameH) continue;
        uint32_t *row = &mFrame[(size_t)dy * mFrameW];
        const uint32_t *src = &pTex->px[(size_t)y * pTex->w];
        for (int x = 0; x < pTex->w; ++x) {
            int dx = pX + x;
            if (dx < 0 || dx >= mFrameW) continue;
            uint32_t s = src[x];
            uint32_t a = s >> 24;
            if (!a) continue;
            if (a == 255) { row[dx] = s; continue; }
            uint32_t d = row[dx], ia = 255 - a;
            uint32_t r = ((s >> 16) & 255) + (((d >> 16) & 255) * ia) / 255;
            uint32_t g = ((s >> 8) & 255) + (((d >> 8) & 255) * ia) / 255;
            uint32_t b = (s & 255) + ((d & 255) * ia) / 255;
            row[dx] = 0xFF000000u | (std::min(r, 255u) << 16) | (std::min(g, 255u) << 8) | std::min(b, 255u);
        }
    }
}

void cHDRenderer::compose(cScreenSurface *pSurface, cScreenSurface *pBitmap, const uint8_t *pBitmapMemory,
                          const uint8_t *pColorData, const uint8_t *pColorRam,
                          cSprite **pSprites, const std::vector<sBackgroundColor> &pBackground, bool pTextScreen) {
    const int S = mScale;
    mFrameW = (int)pSurface->GetWidth() * S;
    mFrameH = (int)pSurface->GetHeight() * S;
    mFrame.assign((size_t)mFrameW * mFrameH, 0xFF000000u);

    // Text screens (menus, high scores): the original surface, enlarged
    if (pTextScreen) {
        const uint8_t *buf = pSurface->GetSurfaceBuffer();
        for (int y = 0; y < (int)pSurface->GetHeight(); ++y)
            for (int x = 0; x < (int)pSurface->GetWidth(); ++x) {
                uint8_t c = buf[y * pSurface->GetWidth() + x];
                if (c && c < 16) fillBlock(x * S, y * S, S, S, palColor(c));
            }
        return;
    }

    // Intro title screen: painted background with the logo (titolo_intro.png)
    sTexture *introBg = mIntroTitle ? textureGet("titolo_intro", 320 * S, 200 * S, -1) : nullptr;
    if (introBg)
        blit(introBg, BMP_X * S, BMP_Y * S);

    // Raster background bands (intro)
    if (!introBg)
    for (const auto &b : pBackground)
        for (int y = b.mStart; y < b.mStop; ++y)
            fillBlock(BMP_X * S, y * S, ((int)pSurface->GetWidth() - 26 - 20) * S, S, palColor(b.mColor));

    // Title screen
    if (mTitleMode) {
        if (sTexture *t = textureGet("title", 320 * S, 200 * S, -1)) {
            blit(t, BMP_X * S, BMP_Y * S);
            return;
        }
    }

    // Room backdrop
    if (mRoomMode) {
        if (sTexture *t = textureGet("backdrop", 320 * S, 200 * S, -1)) {
            if (mBackdropDim < 0.999f) {
                std::ostringstream k; k << "backdrop_dim";
                auto it = mTextures.find(k.str());
                if (it == mTextures.end()) {
                    sTexture *d = new sTexture(*t);
                    for (auto &p : d->px) {
                        uint32_t r = (uint32_t)(((p >> 16) & 255) * mBackdropDim), g = (uint32_t)(((p >> 8) & 255) * mBackdropDim), b = (uint32_t)((p & 255) * mBackdropDim);
                        p = (p & 0xFF000000u) | (r << 16) | (g << 8) | b;
                    }
                    mTextures[k.str()] = d;
                    t = d;
                } else t = it->second;
            }
            blit(t, BMP_X * S, BMP_Y * S);
        }
    }

    // Which stamps are still on screen and have an HD texture
    std::fill(mCover.begin(), mCover.end(), 0);
    std::vector<std::pair<const sStamp *, sTexture *>> draws;
    mHoleMap.assign(40 * 200, 0);
    for (const auto &h : mHoles)
        for (int r = 0; r < h.h; ++r) {
            int y = h.py + r;
            if (y < 0 || y >= 200) continue;
            for (int c = 0; c < h.w; ++c) {
                int x = h.cellX + c;
                if (x >= 0 && x < 40) mHoleMap[y * 40 + x] |= h.bits[r * h.w + c];
            }
        }
    if (!mTitleMode) {
        for (const auto &h : mHoles) {
            std::ostringstream name; name << "buco_" << h.id;
            if (sTexture *tex = textureGet(name.str(), h.w * 8 * S, h.h * S, -1))
                draws.push_back({ &h, tex });
        }
        for (const auto &s : mStamps) {
            if (!stampValid(s, pBitmapMemory))
                continue;
            int tint = -1;
            auto tr = mTintGfx.find(s.id);
            if (tr != mTintGfx.end())
                tint = tr->second.slot == 1 ? (s.screenColor >> 4) : tr->second.slot == 2 ? (s.screenColor & 15) : (s.colorRam & 15);
            std::ostringstream name; name << "gfx_" << s.id;
            sTexture *tex = textureGet(name.str(), s.w * 8 * S, s.h * S, tint);
            if (!tex)
                continue;
            draws.push_back({ &s, tex });
            for (int r = 0; r < s.h; ++r) {
                int y = s.py + r;
                if (y < 0 || y >= 200) continue;
                for (int c = 0; c < s.w; ++c) {
                    int cx = s.cellX + c;
                    if (cx < 0 || cx >= 40) continue;
                    uint8_t b = s.bits[r * s.w + c];
                    for (int p = 0; p < 4; ++p)
                        if ((b >> (6 - p * 2)) & 3)
                            mCover[y * 320 + cx * 8 + p * 2] = mCover[y * 320 + cx * 8 + p * 2 + 1] = 1;
                }
            }
        }
    }

    std::stable_sort(draws.begin(), draws.end(), [](const std::pair<const sStamp *, sTexture *> &a,
                                                    const std::pair<const sStamp *, sTexture *> &b) {
        return a.first->seq < b.first->seq; });

    // Original bitmap pixels not replaced by an HD texture
    const uint8_t *bmp = pBitmap->GetSurfaceBuffer();
    if (introBg) {
        // the logo and the byline are in the background image: hide their C64 text, draw the
        // rest (castle name, "press action or menu") with smooth edges and a shadow
        std::vector<uint8_t> col(320 * 200, 0);
        for (int y = 0; y < 200; ++y) {
            if ((y >= 32 && y < 64) || (y >= 112 && y < 120)) continue;
            for (int x = 0; x < 320; ++x) {
                uint8_t c = bmp[y * pBitmap->GetWidth() + x];
                if (c && c < 16 && !mCover[y * 320 + x]) col[y * 320 + x] = c;
            }
        }
        smoothPixels(col);
    } else
    for (int y = 0; y < 200; ++y)
        for (int x = 0; x < 320; ++x) {
            uint8_t c = bmp[y * pBitmap->GetWidth() + x];
            if (!c || c >= 16 || mCover[y * 320 + x]) continue;
            fillBlock((BMP_X + x) * S, (BMP_Y + y) * S, S, S, palColor(c));
        }

    // HD images, in drawing order
    for (auto &d : draws) {
        blit(d.second, (BMP_X + d.first->cellX * 8) * S, (BMP_Y + d.first->py) * S);
        // Live light overlay: colour read from the C64 colour memory now (the game recolours
        // some objects, e.g. the teleport booth, by changing only the colour data)
        auto lr = mLightGfx.find(d.first->id);
        if (lr == mLightGfx.end() || !pColorData || !pColorRam)
            continue;
        int cx = d.first->cellX + lr->second.dx, cy = (d.first->py >> 3) + lr->second.dy;
        if (cx < 0 || cx >= 40 || cy < 0 || cy >= 25)
            continue;
        uint8_t sc = pColorData[cy * 40 + cx], cr = pColorRam[cy * 40 + cx];
        int col = lr->second.slot == 1 ? (sc >> 4) : lr->second.slot == 2 ? (sc & 15) : (cr & 15);
        std::ostringstream ln; ln << "gfx_" << d.first->id << "_luce";
        sTexture *lt = textureGet(ln.str(), d.first->w * 8 * S, d.first->h * S, col);
        if (lt)
            blit(lt, (BMP_X + d.first->cellX * 8) * S, (BMP_Y + d.first->py) * S);
    }

    // Sprites (same order as cScreen::spriteDraw)
    sScreenPiece *pieces = pBitmap->screenPiecesGet();
    for (int i = 7; i >= 0; --i) {
        cSprite *sp = pSprites[i];
        if (!sp || !sp->_rEnabled || !sp->_surface)
            continue;
        int sw = (int)sp->_surface->GetWidth(), sh = (int)sp->_surface->GetHeight();
        sTexture *tex = nullptr;
        if (sp->mImageID >= 0) {
            int tint = mTintSpr.count(sp->mImageID) ? (sp->_color & 15) : -1;
            std::ostringstream name; name << "spr_" << sp->mImageID;
            tex = textureGet(name.str(), sw * S, sh * S, tint);
        }
        // Behind-the-background sprites: hide where the bitmap has a foreground pixel
        auto hidden = [&](int sx, int sy) {
            if (!sp->_rPriority) return false;
            int bx = sx - BMP_X, by = sy - BMP_Y;
            if (bx < 0 || by < 0 || bx >= 320 || by >= 200) return false;
            return pieces[by * pBitmap->GetWidth() + bx].mPriority == ePriority_Foreground;
        };
        if (tex) {
            for (int y = 0; y < tex->h; ++y) {
                int dy = (int)sp->mY * S + y;
                if (dy < 0 || dy >= mFrameH) continue;
                for (int x = 0; x < tex->w; ++x) {
                    int dx = (int)sp->mX * S + x;
                    if (dx < 0 || dx >= mFrameW) continue;
                    uint32_t s = tex->px[(size_t)y * tex->w + x];
                    uint32_t a = s >> 24;
                    if (!a || hidden(dx / S, dy / S)) continue;
                    uint32_t &d = mFrame[(size_t)dy * mFrameW + dx];
                    if (a == 255) { d = s; continue; }
                    uint32_t ia = 255 - a;
                    uint32_t r = ((s >> 16) & 255) + (((d >> 16) & 255) * ia) / 255;
                    uint32_t g = ((s >> 8) & 255) + (((d >> 8) & 255) * ia) / 255;
                    uint32_t b = (s & 255) + ((d & 255) * ia) / 255;
                    d = 0xFF000000u | (std::min(r, 255u) << 16) | (std::min(g, 255u) << 8) | std::min(b, 255u);
                }
            }
        } else {
            const uint8_t *buf = sp->_surface->GetSurfaceBuffer();
            for (int y = 0; y < sh; ++y)
                for (int x = 0; x < sw; ++x) {
                    uint8_t c = buf[y * sw + x];
                    if (!c || c >= 16) continue;
                    int sx = sp->mX + x, sy = sp->mY + y;
                    if (sx < BMP_X || sx >= BMP_X + 320) continue;
                    if (hidden(sx, sy)) continue;
                    fillBlock(sx * S, sy * S, S, S, palColor(c));
                }
        }
    }

    // Keep the side borders clean, as the original blit does
    fillBlock(0, 0, BMP_X * S, mFrameH, 0xFF000000u);
    fillBlock((BMP_X + 320) * S, 0, mFrameW - (BMP_X + 320) * S, mFrameH, 0xFF000000u);
}

void cHDRenderer::present(SDL_Renderer *pRenderer, int pSrcX, int pSrcY, int pSrcW, int pSrcH) {
    if (mFrame.empty())
        return;
    int tw = 0, th = 0;
    if (mTexture)
        SDL_QueryTexture(mTexture, nullptr, nullptr, &tw, &th);
    if (!mTexture || tw != mFrameW || th != mFrameH) {
        if (mTexture) SDL_DestroyTexture(mTexture);
        mTexture = SDL_CreateTexture(pRenderer, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_STREAMING, mFrameW, mFrameH);
#if SDL_VERSION_ATLEAST(2, 0, 12)
        SDL_SetTextureScaleMode(mTexture, SDL_ScaleModeLinear);
#endif
    }
    SDL_UpdateTexture(mTexture, nullptr, mFrame.data(), mFrameW * 4);
    SDL_Rect src = { pSrcX * mScale, pSrcY * mScale, pSrcW * mScale, pSrcH * mScale };
    SDL_RenderCopy(pRenderer, mTexture, &src, nullptr);
}
