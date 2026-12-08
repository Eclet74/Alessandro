/*
 *  The Castles of Dr. Creep - HD renderer (see hdRenderer.h)
 */

#define STB_IMAGE_IMPLEMENTATION
#define STBI_ONLY_PNG
#include "stb_image.h"
#define STB_TRUETYPE_IMPLEMENTATION
#define STBTT_STATIC
#include "stb_truetype.h"

#include "../stdafx.h"
#include "../vic-ii/sprite.h"
#include "../vic-ii/screen.h"
#include "hdRenderer.h"

#include <fstream>
#include <sstream>
#include <algorithm>
#include <cstring>
#include <cmath>
#include <functional>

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
    fontLoad(mFontTitle, mPath + mFontTitleFile);
    fontLoad(mFontBody, mPath + mFontBodyFile);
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
        } else if (key == "davanti") {
            std::string kind; int id;
            while (ss >> kind >> id)
                if (kind == "gfx") mFrontGfx[id] = true;
        } else if (key == "oggetto") {
            std::string type; sObjectRule r;
            if (ss >> type >> r.w >> r.h >> r.dx >> r.dy) mObjectRules[type] = r;
        } else if (key == "font_titoli") {
            ss >> mFontTitleFile;
        } else if (key == "font_testo") {
            ss >> mFontBodyFile;
        } else if (key == "testo_minuscolo") {
            int v; if (ss >> v) mSentenceCase = v != 0;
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
    mObjects.clear();
    mMapRooms.clear();
    mMapDoors.clear();
}

void cHDRenderer::mapRoom(int pPosX, int pPosY, int pCells, int pRows, int pColor) {
    if (!mEnabled)
        return;
    sMapRoom r;
    r.cellX = (pPosX - 0x10) >> 2;
    r.py = pPosY >= 0xDC ? pPosY - 256 : pPosY;
    r.w = pCells; r.h = pRows; r.col = pColor & 15;
    mMapRooms.push_back(r);
}

void cHDRenderer::objectSet(const char *pType, int pIndex, int pPosX, int pPosY, int pState, int pTint) {
    if (!mEnabled || !mObjectRules.count(pType))
        return;
    for (auto &o : mObjects)
        if (o.type == pType && o.index == pIndex) {
            o.state = pState;
            if (pTint >= 0) o.tint = pTint;
            return;
        }
    sObject o;
    o.type = pType; o.index = pIndex; o.state = pState; o.tint = pTint;
    o.cellX = (pPosX - 0x10) >> 2;
    o.py = pPosY >= 0xDC ? pPosY - 256 : pPosY;
    o.seq = ++mSeq;
    mObjects.push_back(o);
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
    if (mMapMode && pId >= 0x0E && pId <= 0x11) {
        // map: a door between rooms (the game erases a notch in the room edge)
        sMapDoor d{ 9999, 9999, -9999, -9999 };
        for (int r = 0; r < s.h; ++r)
            for (int c = 0; c < s.w; ++c)
                for (int p = 0; p < 4; ++p)
                    if ((pImage[3 + r * s.w + c] >> (6 - p * 2)) & 3) {
                        int x = (s.cellX + c) * 8 + p * 2, y = s.py + r;
                        d.x0 = std::min(d.x0, x); d.y0 = std::min(d.y0, y);
                        d.x1 = std::max(d.x1, x + 2); d.y1 = std::max(d.y1, y + 1);
                    }
        if (d.x1 > d.x0)
            mMapDoors.push_back(d);
    }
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
    if (pId == 0x95 && mPendCh >= 0) {          // a character of a string
        s.ch = mPendCh; s.tcol = mPendCol; s.tfont = mPendFont;
    }
    mPendCh = -1;
    if (pId == 0x93 && !mPendTime.empty())      // time display: drawn as text
        s.label = mPendTime;
    // an empty image (e.g. the pole piece drawn through a walkway) draws nothing: it must not
    // replace the image already at this place (a space of a text does)
    if (s.ch < 0 && std::all_of(s.bits.begin(), s.bits.end(), [](uint8_t b) { return b == 0; }))
        return;
    int cellRows = ((s.h - 1) >> 3) + 1;
    s.screenColor = pImage[3 + s.w * s.h];
    s.colorRam = pImage[3 + s.w * s.h + s.w * cellRows];
    s.seq = ++mSeq;

    // A new image at the same place replaces the previous one (animation frames)
    mStamps.erase(std::remove_if(mStamps.begin(), mStamps.end(), [&](const sStamp &o) {
        return o.cellX == s.cellX && o.py == s.py; }), mStamps.end());
    mStamps.push_back(s);
    if (mStamps.size() > 2000)
        mStamps.erase(mStamps.begin());
}

// A stamp is still on screen if every pixel bit it drew is still set in bitmap memory
bool cHDRenderer::stampValid(const sStamp &pStamp, const uint8_t *pBitmap) const {
    if (!pBitmap)
        return false;
    if (pStamp.ch == ' ' || (pStamp.ch >= 0 && std::all_of(pStamp.bits.begin(), pStamp.bits.end(), [](uint8_t b) { return b == 0; }))) {
        // a space is still there while its cells stay empty
        for (int r = 0; r < pStamp.h; ++r) {
            int y = pStamp.py + r;
            if (y < 0 || y >= 200) continue;
            for (int c = 0; c < pStamp.w; ++c) {
                int x = pStamp.cellX + c;
                if (x >= 0 && x < 40 && pBitmap[(y >> 3) * 320 + x * 8 + (y & 7)]) return false;
            }
        }
        return true;
    }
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

// ---------------------------------------------------------------------------
// Text: strings printed by the game, drawn with TrueType fonts (data/hd/font)
// ---------------------------------------------------------------------------
bool cHDRenderer::fontLoad(sFont &pFont, const std::string &pFile) {
    std::ifstream f(pFile, std::ios::binary);
    if (!f.good())
        return false;
    pFont.data.assign(std::istreambuf_iterator<char>(f), std::istreambuf_iterator<char>());
    pFont.info.assign(sizeof(stbtt_fontinfo), 0);
    stbtt_fontinfo *fi = (stbtt_fontinfo *)pFont.info.data();
    pFont.ok = stbtt_InitFont(fi, pFont.data.data(), stbtt_GetFontOffsetForIndex(pFont.data.data(), 0)) != 0;
    return pFont.ok;
}

const cHDRenderer::sGlyph *cHDRenderer::glyphGet(sFont &pFont, int pFontNo, int pCode, int pPx) {
    uint64_t key = ((uint64_t)pFontNo << 48) | ((uint64_t)(uint32_t)pPx << 24) | (uint32_t)pCode;
    auto it = mGlyphs.find(key);
    if (it != mGlyphs.end())
        return &it->second;
    stbtt_fontinfo *fi = (stbtt_fontinfo *)pFont.info.data();
    float sc = stbtt_ScaleForPixelHeight(fi, (float)pPx);
    sGlyph g;
    unsigned char *bm = stbtt_GetCodepointBitmap(fi, sc, sc, pCode, &g.w, &g.h, &g.xoff, &g.yoff);
    if (bm) {
        g.a.assign(bm, bm + g.w * g.h);
        stbtt_FreeBitmap(bm, nullptr);
    }
    return &(mGlyphs[key] = g);
}

int cHDRenderer::textWidth(sFont &pFont, int pFontNo, const std::string &pText, int pPx) {
    (void)pFontNo;
    stbtt_fontinfo *fi = (stbtt_fontinfo *)pFont.info.data();
    float sc = stbtt_ScaleForPixelHeight(fi, (float)pPx), w = 0;
    for (size_t i = 0; i < pText.size(); ++i) {
        int adv, lsb;
        stbtt_GetCodepointHMetrics(fi, (unsigned char)pText[i], &adv, &lsb);
        w += adv * sc;
        if (i + 1 < pText.size())
            w += stbtt_GetCodepointKernAdvance(fi, (unsigned char)pText[i], (unsigned char)pText[i + 1]) * sc;
    }
    return (int)std::ceil(w);
}

void cHDRenderer::blendPixel(int pX, int pY, uint32_t pRgb, float pA) {
    if (pA <= 0.0f || pX < 0 || pY < 0 || pX >= mFrameW || pY >= mFrameH) return;
    if (pA > 1.0f) pA = 1.0f;
    uint32_t &d = mFrame[(size_t)pY * mFrameW + pX];
    float ia = 1.0f - pA;
    uint32_t r = (uint32_t)(((pRgb >> 16) & 255) * pA + ((d >> 16) & 255) * ia);
    uint32_t g = (uint32_t)(((pRgb >> 8) & 255) * pA + ((d >> 8) & 255) * ia);
    uint32_t b = (uint32_t)((pRgb & 255) * pA + (d & 255) * ia);
    d = 0xFF000000u | (r << 16) | (g << 8) | b;
}

void cHDRenderer::textDraw(sFont &pFont, int pFontNo, const std::string &pText, const std::vector<uint32_t> &pColors, int pX, int pBaseline, int pPx) {
    stbtt_fontinfo *fi = (stbtt_fontinfo *)pFont.info.data();
    float sc = stbtt_ScaleForPixelHeight(fi, (float)pPx);
    const int sh = std::max(1, pPx / 14);
    for (int pass = 0; pass < 2; ++pass) {
        float x = (float)pX;
        for (size_t i = 0; i < pText.size(); ++i) {
            int code = (unsigned char)pText[i];
            int adv, lsb;
            stbtt_GetCodepointHMetrics(fi, code, &adv, &lsb);
            const sGlyph *g = glyphGet(pFont, pFontNo, code, pPx);
            int gx = (int)std::lround(x) + g->xoff, gy = pBaseline + g->yoff;
            for (int y = 0; y < g->h; ++y)
                for (int xx = 0; xx < g->w; ++xx) {
                    uint8_t a = g->a[y * g->w + xx];
                    if (!a) continue;
                    if (pass == 0) {
                        blendPixel(gx + xx + sh, gy + y + sh, 0x000000u, a / 255.0f * 0.8f);
                        blendPixel(gx + xx + sh / 2, gy + y + sh, 0x000000u, a / 255.0f * 0.5f);
                    } else
                        blendPixel(gx + xx, gy + y, pColors[i] & 0xFFFFFFu, a / 255.0f);
                }
            x += adv * sc;
            if (i + 1 < pText.size())
                x += stbtt_GetCodepointKernAdvance(fi, code, (unsigned char)pText[i + 1]) * sc;
        }
    }
}

// Characters still on screen, joined into lines: same row, size and colour, adjacent cells
void cHDRenderer::textRuns(const uint8_t *pBitmapMemory, std::vector<sTextRun> &pRuns) {
    std::vector<const sStamp *> chars;
    for (const auto &s : mStamps)
        if (s.ch >= 0 && stampValid(s, pBitmapMemory))
            chars.push_back(&s);
    std::sort(chars.begin(), chars.end(), [](const sStamp *a, const sStamp *b) {
        return a->py != b->py ? a->py < b->py : a->cellX < b->cellX; });
    for (size_t i = 0; i < chars.size();) {
        const sStamp *f = chars[i];
        sTextRun run{ f->cellX * 8, f->py, 0, f->h, f->tcol, f->tfont, "", {}, false };
        int nextX = f->cellX;
        size_t j = i;
        for (; j < chars.size(); ++j) {
            const sStamp *c = chars[j];
            if (c->py != f->py || c->cellX != nextX || c->h != f->h) break;
            run.text += (char)c->ch;
            run.cols.push_back((uint8_t)c->tcol);
            nextX = c->cellX + c->w;
        }
        run.w = nextX * 8 - run.x;
        i = j;
        // trim spaces (keep the box, which is what the C64 text covered)
        size_t a = run.text.find_first_not_of(' '), b = run.text.find_last_not_of(' ');
        if (a == std::string::npos) continue;
        int cw = run.text.empty() ? 16 : run.w / (int)run.text.size();
        run.x += (int)a * cw;
        run.w = (int)(b - a + 1) * cw;
        run.text = run.text.substr(a, b - a + 1);
        run.cols = std::vector<uint8_t>(run.cols.begin() + a, run.cols.begin() + b + 1);
        run.col = run.cols[0];
        // words printed separately on the same line, one space apart: one line
        if (!pRuns.empty()) {
            sTextRun &p = pRuns.back();
            if (p.y == run.y && p.h == run.h && run.x > p.x + p.w && run.x - (p.x + p.w) <= 16) {
                p.text += ' ';
                p.cols.push_back(run.cols[0]);
                p.text += run.text;
                p.cols.insert(p.cols.end(), run.cols.begin(), run.cols.end());
                p.w = run.x + run.w - p.x;
                continue;
            }
        }
        pRuns.push_back(run);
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

    // Title screen: full window picture (titolo_schermo.png, the whole visible area 366x272
    // from (8,15), as cScreen presents it), else the picture in the C64 screen area
    if (mTitleMode) {
        if (sTexture *t = textureGet("titolo_schermo", 366 * S, 272 * S, -1)) {
            blit(t, 8 * S, 15 * S);
            return;
        }
        if (sTexture *t = textureGet("title", 320 * S, 200 * S, -1)) {
            blit(t, BMP_X * S, BMP_Y * S);
            return;
        }
    }

    // Map: full window background (the castle plan)
    if (mMapMode)
        if (sTexture *t = textureGet("mappa_sfondo", 366 * S, 272 * S, -1))
            blit(t, 8 * S, 15 * S);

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
    std::vector<const sStamp *> labels;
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
            if (s.ch >= 0)
                continue;                       // characters: see textRuns
            if (!stampValid(s, pBitmapMemory))
                continue;
            if (!s.label.empty() && mFontBody.ok) {
                labels.push_back(&s);
                for (int r = 0; r < s.h; ++r)
                    for (int x = std::max(0, s.cellX * 8); x < std::min(320, (s.cellX + s.w) * 8); ++x)
                        if (s.py + r >= 0 && s.py + r < 200) mCover[(s.py + r) * 320 + x] = 1;
                continue;
            }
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

    // Map rooms replace the C64 squares
    if (mMapMode)
        for (const auto &r : mMapRooms)
            for (int y = std::max(0, r.py); y < std::min(200, r.py + r.h * 8); ++y)
                for (int x = std::max(0, r.cellX * 8); x < std::min(320, (r.cellX + r.w) * 8); ++x)
                    mCover[y * 320 + x] = 1;

    // Text lines printed by the game: their C64 pixels are replaced by TrueType text
    std::vector<sTextRun> runs;
    if (mFontBody.ok && mFontTitle.ok) {
        for (const auto &s : mStamps) {
            if (s.ch < 0 || !stampValid(s, pBitmapMemory)) continue;
            for (int r = 0; r < s.h; ++r) {
                int y = s.py + r;
                if (y < 0 || y >= 200) continue;
                for (int x = std::max(0, s.cellX * 8); x < std::min(320, (s.cellX + s.w) * 8); ++x)
                    mCover[y * 320 + x] = 1;
            }
        }
        textRuns(pBitmapMemory, runs);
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

    if (mMapMode)
        mapDraw(S);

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

    // Scene objects (state set by the game)
    for (const auto &o : mObjects) {
        const sObjectRule &r = mObjectRules[o.type];
        std::ostringstream n; n << o.type << "_" << o.state;
        sTexture *t = textureGet(n.str(), r.w * S, r.h * S, o.tint);
        if (!t) t = textureGet(o.type, r.w * S, r.h * S, o.tint);
        if (t) blit(t, (BMP_X + o.cellX * 8 + r.dx) * S, (BMP_Y + o.py + r.dy) * S);
    }

    // Text
    {
        // paragraphs: lines touching the line above or below; a paragraph whose lines are all
        // centred on the screen stays centred
        std::vector<int> group(runs.size());
        for (size_t i = 0; i < runs.size(); ++i) group[i] = (int)i;
        std::function<int(int)> root = [&](int i) { return group[i] == i ? i : group[i] = root(group[i]); };
        for (size_t i = 0; i < runs.size(); ++i)
            for (size_t j = i + 1; j < runs.size(); ++j) {
                const sTextRun &a = runs[i], &b = runs[j];
                if ((b.y == a.y + a.h || a.y == b.y + b.h) && a.x < b.x + b.w + 24 && b.x < a.x + a.w + 24)
                    group[root((int)j)] = root((int)i);
            }
        std::map<int, bool> groupCentred;
        for (size_t i = 0; i < runs.size(); ++i) {
            const sTextRun &r = runs[i];
            bool c = r.x >= 8 && std::abs(r.x - (320 - (r.x + r.w))) <= 16;
            auto it = groupCentred.find(root((int)i));
            groupCentred[root((int)i)] = (it == groupCentred.end() ? true : it->second) && c;
        }
        bool capNext = true;
        for (size_t ri = 0; ri < runs.size(); ++ri) {
            const sTextRun &r = runs[ri];
            if (introBg && ((r.y >= 32 && r.y < 64) || (r.y >= 112 && r.y < 120)))
                continue;                       // the logo and the byline are in the background image
            // a line with another line just above or below is part of a paragraph
            int gr = root((int)ri);
            bool para = false;
            for (size_t j = 0; j < runs.size(); ++j)
                if (j != ri && root((int)j) == gr) para = true;
            bool centered = para ? groupCentred[gr] : std::abs(r.x - (320 - (r.x + r.w))) <= 16;
            bool title = r.font >= 2 || (centered && !para);
            sFont &font = title ? mFontTitle : mFontBody;
            int fontNo = title ? 1 : 2;
            std::string text = r.text;
            if (!title && mSentenceCase) {
                for (size_t i = 0; i < text.size(); ++i) {
                    char c = text[i];
                    if (c >= 'A' && c <= 'Z') {
                        bool word = (i == 0 || text[i - 1] == ' ') && (i + 1 == text.size() || text[i + 1] == ' ' || text[i + 1] == '\'');
                        bool name = false;
                        if (i == 0 || text[i - 1] == ' ')
                            for (const char *n : { "FRANKENSTEIN", "CREEP", "DOCTOR", "DR", "HOBBS", "ED" }) {
                                size_t l = strlen(n);
                                if (text.compare(i, l, n) == 0 && (i + l == text.size() || !isalpha((unsigned char)text[i + l]))) name = true;
                            }
                        if (!capNext && !(c == 'I' && word) && !name) text[i] = (char)(c - 'A' + 'a');
                        if (name) {     // keep the rest of the name as is, then lower case
                            size_t e = i; while (e < text.size() && isalpha((unsigned char)text[e])) ++e;
                            for (size_t k = i + 1; k < e; ++k) text[k] = (char)tolower((unsigned char)text[k]);
                            i = e - 1;
                        }
                        capNext = false;
                    } else if (c == '.' || c == '!' || c == '?')
                        capNext = true;
                    else if (c >= '0' && c <= '9')
                        capNext = false;
                }
            } else
                capNext = true;
            stbtt_fontinfo *fi = (stbtt_fontinfo *)font.info.data();
            int boxW = r.w * S, boxH = r.h * S;
            int px = (int)(boxH * (title ? (para ? 1.05f : 1.3f) : 1.15f));
            int ix0, iy0, ix1, iy1;
            stbtt_GetCodepointBox(fi, 'H', &ix0, &iy0, &ix1, &iy1);
            int w = textWidth(font, fontNo, text, px);
            if (w > boxW) { px = px * boxW / w; w = textWidth(font, fontNo, text, px); }
            float capH = iy1 * stbtt_ScaleForPixelHeight(fi, (float)px);
            int top = (BMP_Y + r.y) * S;
            int base = top + (int)((boxH + capH) / 2);
            int x = (BMP_X + r.x) * S;
            if (centered) x = (BMP_X + r.x) * S + (boxW - w) / 2;
            // dark C64 colours are hard to read on the dark walls: lighten them
            std::vector<uint32_t> cols;
            for (uint8_t ci : r.cols) {
                uint32_t c = palColor(ci);
                float cr = ((c >> 16) & 255) / 255.0f, cg = ((c >> 8) & 255) / 255.0f, cb = (c & 255) / 255.0f;
                float lum = 0.3f * cr + 0.59f * cg + 0.11f * cb;
                if (lum < 0.55f) {
                    float k = (0.55f - lum) / (1.0f - lum);
                    cr += (1 - cr) * k; cg += (1 - cg) * k; cb += (1 - cb) * k;
                }
                cols.push_back(0xFF000000u | ((uint32_t)(cr * 255) << 16) | ((uint32_t)(cg * 255) << 8) | (uint32_t)(cb * 255));
            }
            textDraw(font, fontNo, text, cols, x, base, px);
        }
    }

    // Time displays (map, escape, high scores)
    for (const sStamp *l : labels) {
        stbtt_fontinfo *fi = (stbtt_fontinfo *)mFontBody.info.data();
        int boxW = l->w * 8 * S, boxH = l->h * S;
        int px = (int)(boxH * 1.45f);
        int w = textWidth(mFontBody, 2, l->label, px);
        if (w > boxW) { px = px * boxW / w; w = textWidth(mFontBody, 2, l->label, px); }
        int ix0, iy0, ix1, iy1;
        stbtt_GetCodepointBox(fi, '0', &ix0, &iy0, &ix1, &iy1);
        float capH = iy1 * stbtt_ScaleForPixelHeight(fi, (float)px);
        int base = (BMP_Y + l->py) * S + (int)((boxH + capH) / 2);
        int x = (BMP_X + l->cellX * 8) * S + (boxW - w) / 2;
        std::vector<uint32_t> cols(l->label.size(), 0xFFF2E8D0u);
        textDraw(mFontBody, 2, l->label, cols, x, base, px);
    }

    // Test aid: DRCREEP_LOG prints the player sprite position
    static const bool sLog = getenv("DRCREEP_LOG") != nullptr;
    static int sLogCount = 0;
    if (sLog && (++sLogCount % 5) == 0) {
        for (int i = 0; i < 8; ++i)
            if (pSprites[i])
                printf("SPR %d img %d x %d y %d\n", i, pSprites[i]->mImageID, (int)pSprites[i]->mX, (int)pSprites[i]->mY);
        fflush(stdout);
    }

    // Sprites (same order as cScreen::spriteDraw)
    sScreenPiece *pieces = pBitmap->screenPiecesGet();
    mBehindMask.assign((size_t)mFrameW * mFrameH, 0);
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
            // HD images do not hide sprites (see "davanti" below); original pixels still do
            if (mCover[by * 320 + bx]) return false;
            return pieces[by * pBitmap->GetWidth() + bx].mPriority == ePriority_Foreground;
        };
        const bool behind = sp->_rPriority;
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
                    if (behind) mBehindMask[(size_t)dy * mFrameW + dx] = 1;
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
                    if (behind)
                        for (int yy = sy * S; yy < (sy + 1) * S && yy < mFrameH; ++yy)
                            for (int xx = sx * S; xx < (sx + 1) * S && xx < mFrameW; ++xx)
                                mBehindMask[(size_t)yy * mFrameW + xx] = 1;
                }
        }
    }

    // Images in front: drawn again over the sprites that are behind the background
    // (gfx_ID_davanti.png, if present, is the part in front; otherwise the whole image)
    for (auto &d : draws) {
        if (d.first->hole || !mFrontGfx.count(d.first->id))
            continue;
        std::ostringstream fn; fn << "gfx_" << d.first->id << "_davanti";
        const sTexture *ft = textureGet(fn.str(), d.first->w * 8 * S, d.first->h * S, -1);
        if (!ft) ft = d.second;
        int ox = (BMP_X + d.first->cellX * 8) * S, oy = (BMP_Y + d.first->py) * S;
        for (int y = 0; y < ft->h; ++y) {
            int dy = oy + y;
            if (dy < 0 || dy >= mFrameH) continue;
            for (int x = 0; x < ft->w; ++x) {
                int dx = ox + x;
                if (dx < 0 || dx >= mFrameW || !mBehindMask[(size_t)dy * mFrameW + dx]) continue;
                uint32_t s = ft->px[(size_t)y * ft->w + x], a = s >> 24;
                if (!a) continue;
                uint32_t &dp = mFrame[(size_t)dy * mFrameW + dx];
                uint32_t ia = 255 - a;
                uint32_t r = ((s >> 16) & 255) + (((dp >> 16) & 255) * ia) / 255;
                uint32_t g = ((s >> 8) & 255) + (((dp >> 8) & 255) * ia) / 255;
                uint32_t b = (s & 255) + ((dp & 255) * ia) / 255;
                dp = 0xFF000000u | (std::min(r, 255u) << 16) | (std::min(g, 255u) << 8) | std::min(b, 255u);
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


// ---------------------------------------------------------------------------
// Map: rooms as stone tiles in the room colour, doors as lit openings
// ---------------------------------------------------------------------------
static inline float hashf(int x, int y) {
    uint32_t h = (uint32_t)x * 374761393u + (uint32_t)y * 668265263u;
    h = (h ^ (h >> 13)) * 1274126177u;
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0f;
}

void cHDRenderer::mapDraw(int S) {
    for (const auto &r : mMapRooms) {
        uint32_t c = palColor(r.col);
        float cr = ((c >> 16) & 255) / 255.0f, cg = ((c >> 8) & 255) / 255.0f, cb = (c & 255) / 255.0f;
        float lum = 0.3f * cr + 0.59f * cg + 0.11f * cb;
        if (lum < 0.42f) { float k = (0.42f - lum) / (1.0f - lum); cr += (1 - cr) * k; cg += (1 - cg) * k; cb += (1 - cb) * k; }
        int X0 = (BMP_X + r.cellX * 8) * S, Y0 = (BMP_Y + r.py) * S;
        int W = r.w * 8 * S, H = r.h * 8 * S;
        // soft shadow down-right
        for (int y = Y0 + S; y < Y0 + H + 3 * S; ++y)
            for (int x = X0 + S; x < X0 + W + 3 * S; ++x) {
                if (x < X0 + W && y < Y0 + H) continue;
                float dx = std::max(0.0f, (float)(x - (X0 + W)) / S), dy = std::max(0.0f, (float)(y - (Y0 + H)) / S);
                float a = 0.55f * std::max(0.0f, 1.0f - std::sqrt(dx * dx + dy * dy) / 3.0f);
                blendPixel(x, y, 0x000000, a);
            }
        for (int y = Y0; y < Y0 + H; ++y)
            for (int x = X0; x < X0 + W; ++x) {
                float ex = (float)(x - X0) / S, ey = (float)(y - Y0) / S;
                float ew = (float)W / S, eh = (float)H / S;
                int tx = (int)(ex / 8), ty = (int)(ey / 8);
                float k = 1.10f - 0.22f * (ex / ew + ey / eh) * 0.5f;
                k *= 0.93f + 0.14f * hashf(tx + r.cellX * 7, ty + r.py);              // tile
                k *= 0.95f + 0.10f * hashf((int)(ex * 1.5f) + 1000, (int)(ey * 1.5f)); // grain
                float mx = std::fmod(ex, 8.0f), my = std::fmod(ey, 8.0f);
                if (mx < 0.45f || my < 0.45f) k *= 0.72f;                             // joints
                else if (mx < 0.9f || my < 0.9f) k *= 1.10f;                          // lit tile edge
                float d = std::min(std::min(ex, ey), std::min(ew - ex, eh - ey));
                float R = cr * k, G = cg * k, B = cb * k;
                if (d < 0.6f) { R = 0.06f; G = 0.05f; B = 0.07f; }                     // outline
                else if (d < 1.5f) { R *= 0.42f; G *= 0.42f; B *= 0.42f; }             // wall
                else if (d < 2.0f && (ex < 2.0f || ey < 2.0f)) { R = R * 0.6f + 0.4f; G = G * 0.6f + 0.4f; B = B * 0.6f + 0.4f; }
                uint32_t rgb = ((uint32_t)(std::min(1.0f, R) * 255) << 16) | ((uint32_t)(std::min(1.0f, G) * 255) << 8) | (uint32_t)(std::min(1.0f, B) * 255);
                blendPixel(x, y, rgb, 1.0f);
            }
    }
    // doors: warm light in the opening, a little glow around it
    for (const auto &d : mMapDoors) {
        float cx0 = (float)(BMP_X + d.x0), cy0 = (float)(BMP_Y + d.y0), cx1 = (float)(BMP_X + d.x1), cy1 = (float)(BMP_Y + d.y1);
        int x0 = (int)((cx0 - 3) * S), y0 = (int)((cy0 - 3) * S), x1 = (int)((cx1 + 3) * S), y1 = (int)((cy1 + 3) * S);
        for (int y = y0; y < y1; ++y)
            for (int x = x0; x < x1; ++x) {
                float ex = (float)x / S, ey = (float)y / S;
                float dx = std::max(0.0f, std::max(cx0 - ex, ex - cx1)), dy = std::max(0.0f, std::max(cy0 - ey, ey - cy1));
                float dd = std::sqrt(dx * dx + dy * dy);
                if (dd < 0.01f)
                    blendPixel(x, y, 0xFFD27A, 1.0f);
                else
                    blendPixel(x, y, 0xFFB040, 0.55f * std::max(0.0f, 1.0f - dd / 2.6f));
            }
    }
}
