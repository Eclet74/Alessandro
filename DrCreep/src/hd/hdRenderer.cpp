/*
 *  The Castles of Dr. Creep - HD renderer (see hdRenderer.h)
 */

#define STB_IMAGE_IMPLEMENTATION
#define STBI_ONLY_PNG
#define STBI_ONLY_JPEG          // (0.74.0) large opaque backgrounds are JPEG
#include "stb_image.h"
#define STB_TRUETYPE_IMPLEMENTATION
#define STBTT_STATIC
#include "stb_truetype.h"

#include "../stdafx.h"
#include "../vic-ii/sprite.h"
#include "../vic-ii/screen.h"
#include "hdRenderer.h"
#include "../version.h"
#include "hdSettings.h"
#include "hdLang.h"
#include "hdTouch.h"

#include <cmath>
#include <fstream>
#include <sstream>
#include <set>
#include <array>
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

// (0.72.0) Pixel arithmetic of the HD frame. The frame is premultiplied ARGB: opaque
// everywhere in the normal mode (then these give exactly the results of the old code) and
// transparent where the room backdrop shows through when the graphics card draws it (gpu
// mode, see present()), so what is drawn over the backdrop keeps its coverage
static inline uint32_t pxPack(uint32_t a, uint32_t r, uint32_t g, uint32_t b) {
    return (std::min(a, 255u) << 24) | (std::min(r, 255u) << 16) | (std::min(g, 255u) << 8) | std::min(b, 255u);
}
// d covered by a premultiplied colour (r, g, b already scaled by the alpha a)
static inline uint32_t pxOver(uint32_t d, uint32_t r, uint32_t g, uint32_t b, uint32_t a) {
    const uint32_t ia = 255 - a;
    return pxPack(a + ((d >> 24) * ia) / 255, r + (((d >> 16) & 255) * ia) / 255,
                  g + (((d >> 8) & 255) * ia) / 255, b + ((d & 255) * ia) / 255);
}
// d covered by the plain colour rgb at opacity a (0..1)
static inline uint32_t pxOverF(uint32_t d, uint32_t rgb, float a) {
    const float ia = 1.0f - a;
    return pxPack((uint32_t)(a * 255.0f + (d >> 24) * ia + 0.5f),
                  (uint32_t)(((rgb >> 16) & 255) * a + ((d >> 16) & 255) * ia),
                  (uint32_t)(((rgb >> 8) & 255) * a + ((d >> 8) & 255) * ia),
                  (uint32_t)((rgb & 255) * a + (d & 255) * ia));
}
// d darkened by f / 256 (what shows through, the backdrop too, gets darker)
static inline uint32_t pxDarken(uint32_t d, uint32_t f) {
    return pxPack(255 - (((255 - (d >> 24)) * f) >> 8), (((d >> 16) & 255) * f) >> 8, (((d >> 8) & 255) * f) >> 8, ((d & 255) * f) >> 8);
}

cHDRenderer &cHDRenderer::get() {
    static cHDRenderer sInstance;
    return sInstance;
}

bool cHDRenderer::gpuProbe(SDL_Renderer *pRenderer) {
    SDL_RendererInfo info;
    if (!pRenderer || SDL_GetRendererInfo(pRenderer, &info) != 0)
        return false;
    static const char *force = getenv("DRCREEP_GPU");          // test aid: 0 none, 1 any renderer
    if (force && *force == '0') return false;
    if (!(info.flags & SDL_RENDERER_ACCELERATED) && !(force && *force == '1'))
        return false;
    // the frame is premultiplied: it needs a custom blend mode (src * 1 + dst * (1 - src alpha))
    SDL_BlendMode m = SDL_ComposeCustomBlendMode(SDL_BLENDFACTOR_ONE, SDL_BLENDFACTOR_ONE_MINUS_SRC_ALPHA, SDL_BLENDOPERATION_ADD,
                                                 SDL_BLENDFACTOR_ONE, SDL_BLENDFACTOR_ONE_MINUS_SRC_ALPHA, SDL_BLENDOPERATION_ADD);
    SDL_Texture *t = SDL_CreateTexture(pRenderer, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_STREAMING, 4, 4);
    bool ok = t && SDL_SetTextureBlendMode(t, m) == 0;
    if (t) SDL_DestroyTexture(t);
    return ok;
}

bool cHDRenderer::init(SDL_Renderer *pRenderer, const std::string &pDataPath) {
    sHDSettings &st = sHDSettings::get();
    st.load();
    startLog("HD settings read, GPU probe");
    st.gpuAvailable = gpuProbe(pRenderer);
    startLog("GPU rendering %s", st.gpuAvailable ? "available" : "not available");
    {
        SDL_RendererInfo info;
        if (pRenderer && SDL_GetRendererInfo(pRenderer, &info) == 0 && getenv("DRCREEP_LOG")) {
            printf("RENDERER %s accelerated=%d gpu=%d\n", info.name, (info.flags & SDL_RENDERER_ACCELERATED) ? 1 : 0, st.gpuAvailable ? 1 : 0);
            fflush(stdout);
        }
    }
    mPremulBlend = SDL_ComposeCustomBlendMode(SDL_BLENDFACTOR_ONE, SDL_BLENDFACTOR_ONE_MINUS_SRC_ALPHA, SDL_BLENDOPERATION_ADD,
                                              SDL_BLENDFACTOR_ONE, SDL_BLENDFACTOR_ONE_MINUS_SRC_ALPHA, SDL_BLENDOPERATION_ADD);
    mPath = pDataPath + "hd/";
    std::ifstream probe(mPath + "hd.txt");
    mEnabled = probe.good();
    if (!mEnabled)
        return false;
    probe.close();
    configLoad();
    startLog("HD config read");
    kitLoad();
    bivioLoad();
    startLog("HD rooms read");
    mCover.assign(320 * 200, 0);
    fontLoad(mFontTitle, mPath + mFontTitleFile);
    fontLoad(mFontBody, mPath + mFontBodyFile);
    fontLoad(mFontGothic, mPath + "font/UnifrakturMaguntia-Book.ttf");   // optional
    startLog("HD fonts read");
    return true;
}

// hd.txt:  "scala N" | "sfondo_luminosita F" | "tinta gfx|spr ID SLOT" | "luce gfx ID SLOT DX DY"   (# = comment)
void cHDRenderer::configLoad() {
    // Lamp colours: vivid versions of the C64 palette, shared by every coloured light so that
    // two lights with the same game colour look exactly the same (teleport booth and receivers)
    static const uint8_t lamp[16][3] = {
        {40,40,44},{255,255,255},{255,60,44},{60,230,255},{214,84,255},{70,255,90},{70,110,255},{255,236,60},
        {255,146,32},{200,120,50},{255,140,150},{130,130,140},{180,180,190},{170,255,150},{140,170,255},{222,222,232}};
    for (int i = 0; i < 16; ++i)
        mLampRgb[i] = 0xFF000000u | (lamp[i][0] << 16) | (lamp[i][1] << 8) | lamp[i][2];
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
        } else if (key == "varianti") {
            // varianti gfx ID N : gfx_ID.png and gfx_ID_v1..v(N-1).png, one chosen per position
            std::string kind; int id, n;
            if (ss >> kind >> id >> n && kind == "gfx" && n > 1) mVariantsGfx[id] = n;
        } else if (key == "lastra") {
            // lastra gfx ID MODE : walkway piece whose variants are whole slabs, picked per slab
            // (0: its own design, 1: the previous piece's tail left of the oblique joint and its
            // own design right of it, 2: the previous piece's design)
            std::string kind; int id, mode;
            if (ss >> kind >> id >> mode && kind == "gfx") mSlabGfx[id] = mode;
        } else if (key == "materiale") {
            // materiale C NAME : pieces tinted with room colour C use gfx_ID_NAME[_vK].png instead,
            // already in their colours (not tinted)
            int c; std::string name;
            if (ss >> c >> name) mMaterials[c & 15] = name;
        } else if (key == "oggetto") {
            std::string type; sObjectRule r;
            if (ss >> type >> r.w >> r.h >> r.dx >> r.dy) mObjectRules[type] = r;
        } else if (key == "strato") {
            // strato TYPE NAME normale|additivo|moltiplica COLORE(0/1) FRAMES FPS dietro|davanti STATES(*|0,1,..)
            std::string type, mode, pass, states; sLayer l; int col;
            if (ss >> type >> l.name >> mode >> col >> l.frames >> l.fps >> pass >> states) {
                std::string cond;
                if (ss >> cond) l.cond = cond == "presenza" ? 1 : cond == "cambio" ? 2 : cond == "assenza" ? 3 : cond == "occhi" ? 4 : 0;
                l.mode = mode == "additivo" ? BLEND_ADD : mode == "moltiplica" ? BLEND_MULTIPLY : BLEND_NORMAL;
                l.colour = col != 0;
                l.frames = std::max(1, l.frames);
                l.front = pass == "davanti";
                if (states != "*") {
                    std::istringstream st(states); std::string v;
                    while (std::getline(st, v, ',')) if (!v.empty()) l.states.push_back(atoi(v.c_str()));
                }
                mLayers[type].push_back(l);
            }
        } else if (key == "morte") {
            std::string cause; sDeathAnim a;
            if (ss >> cause >> a.frames >> a.fps && a.frames > 0 && a.fps > 0) mDeathAnims[cause] = a;
        } else if (key == "morte_riquadro") {
            ss >> mDeathW >> mDeathH >> mDeathCX >> mDeathFeet;
        } else if (key == "porta_figura") {
            ss >> mFigW >> mFigH >> mFigFeet >> mFigFrames;
            if (mFigFrames < 1) mFigFrames = 1;
        } else if (key == "porta_prospettiva") {
            std::string type; sDoorView v;
            if (ss >> type >> v.cx >> v.cy >> v.hw >> v.depth) mDoorViews[type] = v;
        } else if (key == "sincrono") {
            std::string type; if (ss >> type) mSyncTypes[type] = true;
        } else if (key == "colore_luce") {
            int c, r, g, b;
            if (ss >> c >> r >> g >> b && c >= 0 && c < 16)
                mLampRgb[c] = 0xFF000000u | ((r & 255) << 16) | ((g & 255) << 8) | (b & 255);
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

static const float kBoothDrop = 3.0f; // (0.55.0) teleport.FIGURE_DROP: a figure in a booth drawn lower
static const int SPR_LIFT = 9;
// (0.63.0) the mummy getting up after leaving its tomb: whole time, the drop from the niche's
// ledge (its floor is 12 px above the walking mummy's feet)
static const uint32_t kRiseFallMs = 180, kRiseSitMs = 260;   // (0.66.2) mummy out of its tomb
static const float kRiseDropPx = 12.0f;    // from the niche's floor to the walkway, engine px

cHDRenderer::sTexture *cHDRenderer::textureGet(const std::string &pName, int pW, int pH, int pTint) {
    std::ostringstream key;
    key << pName << "@" << pW << "x" << pH << "#" << pTint;
    auto it = mTextures.find(key.str());
    if (it != mTextures.end())
        return it->second;
    if (mMissing.count(pName))
        return nullptr;

    sTexture *tex = loadScaled(mPath + pName + ".png", pW, pH);
    if (!tex)       // (0.74.0) large opaque backgrounds ship as high quality JPEG
        tex = loadScaled(mPath + pName + ".jpg", pW, pH);
    if (!tex) {
        mMissing[pName] = true;
        return nullptr;
    }
    if (pTint >= 0)
        tintTexture(tex, pTint);
    mTextures[key.str()] = tex;
    return tex;
}

std::string cHDRenderer::playerImage(const std::string &pName, int pColour) {
    if (pColour < 0 || (pColour & 15) != mPlayerCol[1] || mPlayerCol[0] == mPlayerCol[1])
        return pName;
    std::string p2 = pName + "_p2";
    if (mMissing.count(p2))
        return pName;
    return p2;      // textureGet marks it missing if there is no such file; callers fall back
}

// ---------------------------------------------------------------------------
// Stamps (images drawn by cCreep::screenDraw)
// ---------------------------------------------------------------------------
void cHDRenderer::stampsClear() {
    mStamps.clear();
    mHoles.clear();
    mObjects.clear();
    mAnimObjects = false;
    mDeath.active = false;
    mMonsterDeaths.clear();
    mMonsterFalls.clear();
    for (auto &w : mWalk) w.active = false;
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
            if (o.state != pState || (pTint >= 0 && o.tint != pTint))
                o.changed = SDL_GetTicks();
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

void cHDRenderer::objectMove(const char *pType, int pIndex, int pPosX, int pPosY, int pState) {
    if (!mEnabled || !mObjectRules.count(pType))
        return;
    objectSet(pType, pIndex, pPosX, pPosY, pState);
    for (auto &o : mObjects)
        if (o.type == pType && o.index == pIndex) {
            o.cellX = (pPosX - 0x10) >> 2;
            o.py = pPosY >= 0xDC ? pPosY - 256 : pPosY;
        }
}

void cHDRenderer::objectPing(const char *pType, int pIndex) {
    for (auto &o : mObjects)
        if (o.type == pType && o.index == pIndex)
            o.ping = SDL_GetTicks();
}

void cHDRenderer::deathStart(const char *pCause, int pSprite, int pColour) {
    if (!mEnabled || mDeathAnims.empty())
        return;
    std::string cause = pCause;
    // (0.63.0) the mummy winding its bandage round the player, when the pack has it
    if (cause == "mummia" && mDeathAnims.count("mummia_avvolge"))
        cause = "mummia_avvolge";
    if (!mDeathAnims.count(cause == "caduta" ? std::string("caduta") : cause))
        cause = "generico";
    if (!mDeathAnims.count(cause))
        return;
    mDeath = sDeath();
    mDeath.active = true;
    mDeath.cause = cause;
    mDeath.sprite = pSprite;
    mDeath.colour = pColour & 15;
    mDeath.t0 = SDL_GetTicks();
}

bool cHDRenderer::monsterDeathStart(const char *pMonster, const char *pCause, int pSpriteX, int pSpriteY) {
    if (!mEnabled)
        return false;
    std::string anim = std::string("mostro_") + pMonster + "_" + pCause;
    if (!mDeathAnims.count(anim))
        return false;
    sMonsterDeath d;
    d.anim = anim;
    d.x = pSpriteX + 9.0f;                           // the monsters' figures are centred on column 9
    d.feetY = pSpriteY + 20.0f;
    d.t0 = SDL_GetTicks();
    for (const auto &o : mMonsterDeaths)             // the game may report one hit more than once
        if (o.anim == anim && std::fabs(o.x - d.x) < 4 && std::fabs(o.feetY - d.feetY) < 4 && d.t0 - o.t0 < 1000)
            return false;
    mMonsterDeaths.push_back(d);
    return true;
}

void cHDRenderer::monsterDeathsDraw(int S) {
    const uint32_t now = SDL_GetTicks();
    for (size_t i = 0; i < mMonsterDeaths.size();) {
        const sMonsterDeath &d = mMonsterDeaths[i];
        const sDeathAnim &a = mDeathAnims[d.anim];
        float t = (now - d.t0) / 1000.0f;
        int frame = (int)(t * a.fps);
        if (frame >= a.frames + 3) {                 // the last frame lingers a moment, then goes
            mMonsterDeaths.erase(mMonsterDeaths.begin() + i);
            continue;
        }
        std::ostringstream n; n << "morte_" << d.anim << "_f" << std::min(frame, a.frames - 1);
        if (sTexture *tex = textureGet(n.str(), mDeathW * S, mDeathH * S, -1))
            blit(tex, (int)((d.x - mDeathCX) * S), (int)((d.feetY - mDeathFeet) * S));
        ++i;
    }
}

// (0.67.1) a monster that walks onto an open trapdoor: the game just removes its sprite. As in
// the title scene, the figure (the frame it had) falls into the hole, hidden while it passes the
// front of the walkway, then seen below it fading out over about two figure heights
void cHDRenderer::monsterFallStart(int pImageID, int pSpriteX, int pSpriteY) {
    if (!mEnabled)
        return;
    const uint32_t now = SDL_GetTicks();
    for (const auto &f : mMonsterFalls)              // reported more than once
        if (std::fabs(f.x - pSpriteX) < 4 && std::fabs(f.y - pSpriteY) < 4 && now - f.t0 < 1500)
            return;
    std::ostringstream n; n << "spr_" << pImageID;
    mMonsterFalls.push_back({ n.str(), (float)pSpriteX, (float)pSpriteY, now });
}

void cHDRenderer::monsterFallsDraw(int S) {
    const uint32_t now = SDL_GetTicks();
    for (size_t i = 0; i < mMonsterFalls.size();) {
        const sMonsterFall &f = mMonsterFalls[i];
        const float t = (now - f.t0) / 1000.0f;
        const float dy = 0.5f * 420.0f * t * t;                  // engine px, as the player's fall
        const float feet0 = f.y + 20.0f;                         // the walkway it stood on
        const float below = (f.y + dy) - (feet0 + 6.0f);         // head under the walkway's front
        const float alpha = below > 0 ? 1.0f - below / 34.0f : 1.0f;
        sTexture *tex = textureGet(f.tex, 24 * S, 21 * S, -1);
        if (alpha <= 0.01f || !tex || t > 3.0f) {
            mMonsterFalls.erase(mMonsterFalls.begin() + i);
            continue;
        }
        const int ox = (int)(f.x * S), oy = (int)((f.y + dy) * S);
        const int clip0 = (int)((feet0 + 2.0f) * S), clip1 = (int)((feet0 + 6.0f) * S);
        const uint32_t ka = (uint32_t)(alpha * 256);
        for (int y = 0; y < tex->h; ++y) {
            const int sy = oy + y;
            if (sy < 0 || sy >= mFrameH || (sy >= clip0 && sy < clip1)) continue;
            for (int x = 0; x < tex->w; ++x) {
                const int sx = ox + x;
                if (sx < 0 || sx >= mFrameW) continue;
                const uint32_t sp = tex->px[(size_t)y * tex->w + x];
                const uint32_t a = ((sp >> 24) * ka) >> 8;
                if (!a) continue;
                uint32_t r = (((sp >> 16) & 255) * ka) >> 8, g = (((sp >> 8) & 255) * ka) >> 8, b = ((sp & 255) * ka) >> 8;
                uint32_t &d = mFrame[(size_t)sy * mFrameW + sx];
                d = pxOver(d, r, g, b, a);
            }
        }
        ++i;
    }
}

float cHDRenderer::deathLength() const {
    auto it = mDeathAnims.find(mDeath.cause);
    if (it == mDeathAnims.end())
        return 0;
    float t = it->second.frames / it->second.fps;
    if (mDeath.cause == "caduta")
        t += mDeath.placed ? mDeath.fallTime : 0.5f;
    return t;
}

bool cHDRenderer::deathPlaying() const {
    if (!mDeath.active)
        return false;
    return (SDL_GetTicks() - mDeath.t0) < (uint32_t)(deathLength() * 1000.0f) + 500u;
}

void cHDRenderer::deathDraw(cSprite **pSprites, int S) {
    (void)pSprites;
    float t = (SDL_GetTicks() - mDeath.t0) / 1000.0f, dy = 0;
    std::string name = mDeath.cause;
    int frame = 0;
    if (mDeath.cause == "caduta" && t < mDeath.fallTime && mDeathAnims.count("caduta_volo")) {
        const sDeathAnim &a = mDeathAnims["caduta_volo"];
        name = "caduta_volo";
        frame = (int)(t * a.fps) % a.frames;
        dy = 0.5f * 420.0f * t * t;
    } else {
        if (mDeath.cause == "caduta") { dy = mDeath.floorY - mDeath.feetY; t -= mDeath.fallTime; }
        const sDeathAnim &a = mDeathAnims[mDeath.cause];
        frame = std::min((int)(t * a.fps), a.frames - 1);
    }
    std::ostringstream n; n << "morte_" << name << "_f" << frame;
    std::string p2 = playerImage(n.str(), mDeath.colour);
    // the bear hug has Frankenstein in it: no tint (it would colour his grey coat)
    // (0.63.0) the same for the mummy's bandages
    const int tint = (mDeath.cause == "frankie" || mDeath.cause == "mummia_avvolge") ? -1 : mDeath.colour;
    sTexture *tex = textureGet(p2, mDeathW * S, mDeathH * S, tint);
    if (tex) { n.str(""); n << p2; }
    else tex = textureGet(n.str(), mDeathW * S, mDeathH * S, tint);
    if (!tex)
        return;
    if (mDeath.left) {
        std::string key = n.str() + "#" + std::to_string(tint) + "@" + std::to_string(S);
        auto it = mFlipped.find(key);
        if (it == mFlipped.end()) {
            sTexture *f = new sTexture(*tex);
            for (int y = 0; y < f->h; ++y)
                std::reverse(f->px.begin() + (size_t)y * f->w, f->px.begin() + (size_t)(y + 1) * f->w);
            it = mFlipped.emplace(key, f).first;
        }
        tex = it->second;
    }
    int x0 = (int)((mDeath.x - mDeathCX) * S), y0 = (int)((mDeath.feetY + dy - mDeathFeet) * S);
    blit(tex, x0, y0);
}

// ---------------------------------------------------------------------------
// Walking through a door (player sprites 30..35: the original figure shrinking in the doorway)
// ---------------------------------------------------------------------------
static const uint32_t kDoorGoneMs = 1100;      // the walk goes on into the tunnel after the sprite is gone

// ---------------------------------------------------------------------------
// Walking figures: smooth walk cycle and the shadow under the feet
// ---------------------------------------------------------------------------
int cHDRenderer::gaitBase(int pImage) {
    if (pImage >= 0 && pImage <= 2) return 0;         // (0.49.0) player walking left
    if (pImage >= 3 && pImage <= 5) return 3;         // (0.49.0) player walking right
    if (pImage >= 75 && pImage <= 77) return 75;      // mummy walking left
    if (pImage >= 78 && pImage <= 80) return 78;      // mummy walking right
    if (pImage >= 132 && pImage <= 134) return 132;   // Frankenstein walking right
    if (pImage >= 135 && pImage <= 137) return 135;   // Frankenstein walking left
    return -1;
}

float cHDRenderer::footX(const std::string &pKey, const sTexture *pTex) {
    auto it = mFootX.find(pKey);
    if (it != mFootX.end())
        return it->second;
    // mean column of the opaque pixels in the lowest rows that hold any
    int last = -1;
    for (int y = pTex->h - 1; y >= 0 && last < 0; --y)
        for (int x = 0; x < pTex->w; ++x)
            if ((pTex->px[(size_t)y * pTex->w + x] >> 24) > 128) { last = y; break; }
    double sum = 0, n = 0;
    for (int y = std::max(0, last - pTex->h / 10); y <= last; ++y)
        for (int x = 0; x < pTex->w; ++x) {
            uint32_t a = pTex->px[(size_t)y * pTex->w + x] >> 24;
            if (a > 128) { sum += x; n += 1; }
        }
    float fx = n > 0 ? (float)(sum / n) : pTex->w * 0.5f;
    mFootX[pKey] = fx;
    return fx;
}

void cHDRenderer::footShadow(float pCx, float pFeetY, int S) {
    // soft ellipse on the walking surface, darkest in the middle (engine px in, frame px out)
    const float rx = 7.0f * S, ry = 1.8f * S, cx = pCx * S, cy = (pFeetY + 0.2f) * S;
    int x0 = (int)(cx - rx), x1 = (int)(cx + rx), y0 = (int)(cy - ry), y1 = (int)(cy + ry);
    int left = BMP_X * S, right = (BMP_X + 320) * S;
    for (int y = std::max(0, y0); y <= y1 && y < mFrameH; ++y)
        for (int x = std::max(left, x0); x <= x1 && x < right && x < mFrameW; ++x) {
            float u = (x + 0.5f - cx) / rx, v = (y + 0.5f - cy) / ry, r2 = u * u + v * v;
            if (r2 >= 1.0f) continue;
            float a = 0.40f * (1.0f - r2 * r2);       // (0.30.1: lighter, was 0.62)
            uint32_t &d = mFrame[(size_t)y * mFrameW + x];
            d = pxDarken(d, (uint32_t)((1.0f - a) * 256));
        }
}

void cHDRenderer::doorWalkUpdate(cSprite **pSprites) {
    uint32_t now = SDL_GetTicks();
    for (int i = 0; i < 8; ++i) {
        sDoorWalk &w = mWalk[i];
        cSprite *sp = pSprites[i];
        int img = (sp && sp->_rEnabled && sp->_surface) ? sp->mImageID : -1;
        bool door = img >= 30 && img <= 35;
        if (!w.active) {
            if (!door || mDoorViews.empty())
                continue;
            // the door in front of which the sprite is
            float fx = sp->mX + 7.5f, fy = sp->mY + 20.0f;
            const sObject *best = nullptr;
            for (const auto &o : mObjects) {
                if (!mDoorViews.count(o.type)) continue;
                const sObjectRule &r = mObjectRules[o.type];
                float ox = (float)(BMP_X + o.cellX * 8 + r.dx), oy = (float)(BMP_Y + o.py + r.dy);
                if (fx >= ox - 6 && fx <= ox + r.w + 6 && fy >= oy && fy <= oy + r.h + 10) { best = &o; break; }
            }
            if (!best)
                continue;
            const sObjectRule &r = mObjectRules[best->type];
            const sDoorView &v = mDoorViews[best->type];
            w = sDoorWalk();
            w.active = true;
            w.in = (img == 30);                // into the door: 30 -> 35; out of it: 35 -> 30
            w.type = best->type;
            w.doorX = (float)(BMP_X + best->cellX * 8 + r.dx);
            w.doorY = (float)(BMP_Y + best->py + r.dy);
            w.ambient = best->tint;
            w.colour = mTintSpr.count(img) ? (sp->_color & 15) : -1;
            // coming out, the original figure starts 2 pixels right and ~0.6 pixels up for each
            // step still to go (table at $34A1): aim at where the player will stand
            if (!w.in) { fx -= 2.0f * (img - 30); fy += 0.6f * (img - 30); }
            w.x0 = fx;
            float feet = fy - w.doorY;
            w.z0 = v.hw / std::max(1.0f, feet - v.cy);
            w.t0 = w.tStep = now;
            w.lastImg = img;
            w.step = w.in ? img - 30 : 35 - img;
            continue;
        }
        if (!w.gone) {
            if (door) {
                if (img != w.lastImg) {
                    w.stepMs = std::min(250u, std::max(50u, now - w.tStep));
                    w.tStep = now;
                    w.lastImg = img;
                    w.step = w.in ? img - 30 : 35 - img;
                }
            } else if (w.in) {
                w.gone = true;                 // the sprite is gone: keep walking into the tunnel
                w.tGone = now;
            } else {
                w.active = false;              // out of the door: the player is back in control
            }
        } else if (now - w.tGone > kDoorGoneMs) {
            w.active = false;
        }
    }
}

bool cHDRenderer::doorWalkPlaying() const {
    for (const auto &w : mWalk)
        if (w.active && w.in)
            return true;
    return false;
}

// Depth in the tunnel (1 = plane of the arch, larger = farther), and the figure's opacity
float cHDRenderer::doorWalkDepth(const sDoorWalk &pW, float &pAlpha) const {
    auto it = mDoorViews.find(pW.type);
    float tunnelEnd = it != mDoorViews.end() ? it->second.depth : 4.6f;
    uint32_t now = SDL_GetTicks();
    float pa = pW.gone ? 1.0f : (pW.step + std::min(1.0f, (now - pW.tStep) / (float)pW.stepMs)) / 6.0f;
    pa = std::min(1.0f, pa);
    float q;
    if (pW.in)
        q = pW.gone ? 0.35f + 0.65f * std::min(1.0f, (now - pW.tGone) / (float)kDoorGoneMs) : 0.35f * pa;
    else
        q = 0.55f * (1.0f - pa);
    float zEnd = tunnelEnd * 0.97f;
    float z = pW.z0 + q * (zEnd - pW.z0);
    pAlpha = std::max(0.0f, std::min(1.0f, (zEnd - z) / 0.9f));
    if (!pW.in)
        pAlpha *= std::min(1.0f, (now - pW.t0) / 180.0f);
    return z;
}

void cHDRenderer::doorWalkDraw(const sDoorWalk &pW, int S) {
    auto it = mDoorViews.find(pW.type);
    if (it == mDoorViews.end())
        return;
    const sDoorView &v = it->second;
    float alpha;
    float z = doorWalkDepth(pW, alpha);
    if (alpha <= 0.01f)
        return;
    float k = pW.z0 / z;                               // scale of the figure (1 = sprite size)
    float vpX = pW.doorX + v.cx;
    float feetY = pW.doorY + v.cy + v.hw / z;           // the tunnel floor in perspective
    float cx = vpX + (pW.x0 - vpX) * k;
    int frame = (int)(fabsf(z - pW.z0) / 0.26f) % mFigFrames;
    std::ostringstream n; n << (pW.in ? "porta_spalle_f" : "porta_fronte_f") << frame;
    sTexture *tex = textureGet(playerImage(n.str(), pW.colour), mFigW * S, mFigH * S, pW.colour);
    if (!tex) tex = textureGet(n.str(), mFigW * S, mFigH * S, pW.colour);
    if (!tex)
        return;
    // light: the room colour beyond the door, the figure darker (against the light) going deeper
    float d = std::max(0.0f, std::min(1.0f, (z - pW.z0) / (v.depth - pW.z0)));
    uint32_t lamp = pW.ambient >= 0 ? mLampRgb[pW.ambient & 15] : 0xFFFFFFFFu;
    float lr = ((lamp >> 16) & 255) / 255.0f, lg = ((lamp >> 8) & 255) / 255.0f, lb = (lamp & 255) / 255.0f;
    float tintK = 0.2f + 0.5f * d, dark = 1.0f - 0.82f * sqrtf(d);
    float mr = (1 - tintK + tintK * lr) * dark, mg = (1 - tintK + tintK * lg) * dark, mb = (1 - tintK + tintK * lb) * dark;
    float hr = lr * 22.0f * d, hg = lg * 22.0f * d, hb = lb * 22.0f * d;   // backlight haze
    // inside the arch the tunnel opening clips the figure
    const sObjectRule &r = mObjectRules[pW.type];
    sTexture *clip = (z > pW.z0 + 0.2f) ? textureGet(pW.type + "_fondo", r.w * S, r.h * S, -1) : nullptr;
    int clipX = (int)(pW.doorX * S), clipY = (int)(pW.doorY * S);

    float dw = tex->w * k, dh = tex->h * k;
    float x0 = cx * S - dw / 2, y0 = feetY * S - mFigFeet * S * k;
    int ix0 = (int)floorf(x0), iy0 = (int)floorf(y0), ix1 = (int)ceilf(x0 + dw), iy1 = (int)ceilf(y0 + dh);
    for (int dy = std::max(0, iy0); dy < std::min(mFrameH, iy1); ++dy) {
        float sy = (dy + 0.5f - y0) / k - 0.5f;
        int ty = (int)floorf(sy); float fy = sy - ty;
        for (int dx = std::max(0, ix0); dx < std::min(mFrameW, ix1); ++dx) {
            if (clip) {
                int cxp = dx - clipX, cyp = dy - clipY;
                if (cxp < 0 || cyp < 0 || cxp >= clip->w || cyp >= clip->h) continue;
                if ((clip->px[(size_t)cyp * clip->w + cxp] >> 24) < 128) continue;
            }
            float sx = (dx + 0.5f - x0) / k - 0.5f;
            int tx = (int)floorf(sx); float fx = sx - tx;
            float acc[4] = { 0, 0, 0, 0 };
            for (int j = 0; j < 4; ++j) {
                int px = tx + (j & 1), py = ty + (j >> 1);
                if (px < 0 || py < 0 || px >= tex->w || py >= tex->h) continue;
                float wgt = ((j & 1) ? fx : 1 - fx) * ((j >> 1) ? fy : 1 - fy);
                uint32_t c = tex->px[(size_t)py * tex->w + px];
                acc[0] += wgt * (c >> 24); acc[1] += wgt * ((c >> 16) & 255);
                acc[2] += wgt * ((c >> 8) & 255); acc[3] += wgt * (c & 255);
            }
            float a = acc[0] * alpha;
            if (a < 1.0f) continue;
            float af = a / 255.0f;
            float sr = acc[1] * alpha * mr + hr * af, sg = acc[2] * alpha * mg + hg * af, sb = acc[3] * alpha * mb + hb * af;
            uint32_t &dp = mFrame[(size_t)dy * mFrameW + dx];
            float ia = 1.0f - af;
            uint32_t R = (uint32_t)std::min(255.0f, sr + ((dp >> 16) & 255) * ia);
            uint32_t G = (uint32_t)std::min(255.0f, sg + ((dp >> 8) & 255) * ia);
            uint32_t B = (uint32_t)std::min(255.0f, sb + (dp & 255) * ia);
            dp = pxPack((uint32_t)(a + (dp >> 24) * ia + 0.5f), R, G, B);
        }
    }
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

    // A new image at the same place replaces the previous one (animation frames); a ladder
    // crossing a walkway (0x29, 0x2C) is drawn over the walkway, which stays; the frames of a
    // trapdoor (0x73..0x78, drawn by the "botola" object) replace only each other, not the
    // walkway at the same place
    // (the same for the frames of a conveyor belt, 0x7E..0x81, drawn by the "nastro" object)
    auto trap = [](int id) { return (id >= 0x73 && id <= 0x78) || (id >= 0x7E && id <= 0x81); };
    if (pId != 0x29 && pId != 0x2C)
        mStamps.erase(std::remove_if(mStamps.begin(), mStamps.end(), [&](const sStamp &o) {
            return o.cellX == s.cellX && o.py == s.py && (!trap(pId) || (trap(o.id) && (o.id >= 0x7E) == (pId >= 0x7E))); }), mStamps.end());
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
        d = pxOverF(d, rgb, a);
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
            row[dx] = pxOver(row[dx], (s >> 16) & 255, (s >> 8) & 255, s & 255, a);
        }
    }
}

// Walkway piece (8 x 8 engine px): pTail left of the slab joint (x + y < 8 on the walking
// surface, rows 0-5; x < 2 on the front face, rows 6-7), pTex right of it
// rows of walkway in front of a pole slot (below buco_37 to the bottom of the front face)
static const int kPoleFrontRows = 5;

// left margin (engine px) of the texts printed from the room's left edge
static const int kTextMargin = 7;

// walkway slab designs 0..kSlabPlain-1 carry no decoration (slabs.py _schedule)
static const int kSlabPlain = 7;

void cHDRenderer::blitSlab(const sTexture *pTex, const sTexture *pTail, int pX, int pY, int pS) {
    if (pTail->w != pTex->w || pTail->h != pTex->h) { blit(pTex, pX, pY); return; }
    for (int y = 0; y < pTex->h; ++y) {
        int dy = pY + y;
        if (dy < 0 || dy >= mFrameH) continue;
        uint32_t *row = &mFrame[(size_t)dy * mFrameW];
        // joint in texture pixels: x + 0.5 >= (8 - (y + 0.5) / S) * S on the top
        float bound = (y < 6 * pS) ? (8.0f * pS - (y + 0.5f)) : 2.0f * pS;
        for (int x = 0; x < pTex->w; ++x) {
            int dx = pX + x;
            if (dx < 0 || dx >= mFrameW) continue;
            const sTexture *t = (x + 0.5f >= bound) ? pTex : pTail;
            uint32_t s = t->px[(size_t)y * t->w + x];
            uint32_t a = s >> 24;
            if (!a) continue;
            if (a == 255) { row[dx] = s; continue; }
            row[dx] = pxOver(row[dx], (s >> 16) & 255, (s >> 8) & 255, s & 255, a);
        }
    }
}

// Premultiplied texture, multiplied by pRgb, blended with pMode
void cHDRenderer::blitBlend(const sTexture *pTex, int pX, int pY, int pMode, uint32_t pRgb) {
    const uint32_t cr = (pRgb >> 16) & 255, cg = (pRgb >> 8) & 255, cb = pRgb & 255;
    for (int y = 0; y < pTex->h; ++y) {
        int dy = pY + y;
        if (dy < 0 || dy >= mFrameH) continue;
        uint32_t *row = &mFrame[(size_t)dy * mFrameW];
        const uint32_t *src = &pTex->px[(size_t)y * pTex->w];
        for (int x = 0; x < pTex->w; ++x) {
            int dx = pX + x;
            if (dx < 0 || dx >= mFrameW) continue;
            uint32_t s = src[x], a = s >> 24;
            if (!a) continue;
            uint32_t sr = ((s >> 16) & 255) * cr / 255, sg = ((s >> 8) & 255) * cg / 255, sb = (s & 255) * cb / 255;
            uint32_t d = row[dx], dr = (d >> 16) & 255, dg = (d >> 8) & 255, db = d & 255, r, g, b;
            uint32_t da = d >> 24, oa = da;
            if (pMode == BLEND_ADD) {
                r = dr + sr; g = dg + sg; b = db + sb;
            } else if (pMode == BLEND_MULTIPLY) {
                // d * lerp(1, colour, alpha): shadows and coloured glass (over a transparent
                // pixel the backdrop behind it is darkened by the mean of the three factors)
                r = dr * (255 - a + sr) / 255; g = dg * (255 - a + sg) / 255; b = db * (255 - a + sb) / 255;
                oa = 255 - (255 - da) * (3 * (255 - a) + sr + sg + sb) / 765;
            } else {
                uint32_t ia = 255 - a;
                r = sr + dr * ia / 255; g = sg + dg * ia / 255; b = sb + db * ia / 255;
                oa = a + da * ia / 255;
            }
            row[dx] = pxPack(oa, r, g, b);
        }
    }
}

// Layers of a scene object for one pass (behind or in front of the sprites)
// ---------------------------------------------------------------------------
// Intro title scene: the player runs from one door to the other, chased by a monster, across
// a random element of the game. Everything is made of the game's own HD images.
// ---------------------------------------------------------------------------
namespace {
    const int   kSceneWalkY = 96;                 // walkway row (C64 pixels); doors stand on it
    const int   kSceneDoorX[2] = { 16, 264 };     // door boxes (40x32)
    const int   kSceneBeltX = 128, kSceneTrapX = 152;
    const float kSceneFeet = kSceneWalkY + 3.0f;  // feet of the figures on the walkway
    const uint32_t kSceneLoop = 10500;            // ms, then a new random variant

    uint32_t sceneRand() {
        static uint32_t s = 0;
        if (!s) s = (SDL_GetTicks() * 2654435761u) | 1u;
        s ^= s << 13; s ^= s >> 17; s ^= s << 5;
        return s;
    }
}

void cHDRenderer::introTitleSet(bool pOn) {
    if (pOn && !mIntroTitle)
        introSceneStart(SDL_GetTicks());
    mIntroTitle = pOn;
}

void cHDRenderer::introSceneStart(uint32_t pNow) {
    static const int walk[] = { 4, 6, 11, 12 };           // walkway (room) colours
    static const int lamp[] = { 5, 2, 7, 14, 4, 13, 8 };  // colours of the next rooms
    mScene = sScene();
    mScene.t0 = mScene.last = pNow;
    mScene.trap = (int)(sceneRand() % 3);                 // 0 nothing, 1 conveyor belt, 2 trapdoor
    static const char *sTrap = getenv("DRCREEP_SCENE_TRAP");   // test aid: force the element
    if (sTrap) mScene.trap = atoi(sTrap) % 3;
    mScene.chaser = (int)(sceneRand() % 2);               // 0 mummy, 1 Frankenstein
    mScene.walkCol = walk[sceneRand() % 4];
    mScene.doorCol[0] = lamp[sceneRand() % 7];
    mScene.doorCol[1] = lamp[sceneRand() % 7];
    // players: player 1, then player 2, and now and then both together
    mScene.who = (sceneRand() % 4 == 0) ? 2 : (mSceneTurn++ & 1);
    mScene.px = mScene.px2 = kSceneDoorX[0] + 20.0f;
    mScene.cx = kSceneDoorX[0] + 20.0f;
}

// HD sprite image (pW x pH C64 pixels), its point (pAx, pAy) at (pX, pY), scaled around it,
// faded, hidden below row pClipY (C64 pixels, < 0 = no clip)
void cHDRenderer::sceneSprite(const std::string &pName, float pX, float pY, int pW, int pH,
                              float pScale, float pAlpha, int pClipY, int pTint, int pClipEnd) {
    const int S = mScale;
    sTexture *t = textureGet(pName, pW * S, pH * S, pTint);
    if (!t || pAlpha <= 0.0f || pScale <= 0.0f)
        return;
    // anchor: visible middle of the figure (x, measured on the HD images), feet (y)
    bool mummy = pName.compare(0, 6, "spr_78") == 0 || pName == "spr_79" || pName == "spr_80";
    bool frankie = pName.compare(0, 7, "spr_132") == 0 || pName == "spr_133" || pName == "spr_134";
    float ax = mummy ? 13.2f : frankie ? 9.6f : 7.4f;
    float ay = 20.0f;
    float ox = (BMP_X + pX - ax * pScale) * S, oy = (BMP_Y + pY - ay * pScale) * S;
    int w = (int)(t->w * pScale + 0.5f), h = (int)(t->h * pScale + 0.5f);
    // rows from pClipY are hidden; with pClipEnd only up to pClipEnd (a band: the front of the
    // walkway a figure falls through, seen again below it)
    int clip = pClipY >= 0 ? (BMP_Y + pClipY) * S : mFrameH;
    int clipEnd = pClipEnd >= 0 ? (BMP_Y + pClipEnd) * S : mFrameH;
    uint32_t ka = (uint32_t)(std::min(1.0f, pAlpha) * 256);
    for (int y = 0; y < h; ++y) {
        int dy = (int)oy + y;
        if (dy < 0 || dy >= mFrameH || (dy >= clip && dy < clipEnd)) continue;
        int sy = std::min(t->h - 1, (int)(y / pScale));
        for (int x = 0; x < w; ++x) {
            int dx = (int)ox + x;
            if (dx < 0 || dx >= mFrameW) continue;
            int sx = std::min(t->w - 1, (int)(x / pScale));
            uint32_t sp = t->px[(size_t)sy * t->w + sx];
            uint32_t a = ((sp >> 24) * ka) >> 8;
            if (!a) continue;
            uint32_t r = (((sp >> 16) & 255) * ka) >> 8, g = (((sp >> 8) & 255) * ka) >> 8, b = ((sp & 255) * ka) >> 8;
            uint32_t &d = mFrame[(size_t)dy * mFrameW + dx];
            d = pxOver(d, r, g, b, a);
        }
    }
}

void cHDRenderer::introSceneDraw(int S) {
    uint32_t now = SDL_GetTicks();
    if (now - mScene.t0 > kSceneLoop)
        introSceneStart(now);
    sScene &sc = mScene;
    float dt = std::min(50u, now - sc.last) / 1000.0f;
    sc.last = now;
    uint32_t t = now - sc.t0;
    mAnimObjects = true;

    const float pTarget = kSceneDoorX[1] + 20.0f;     // middle of the right door
    const float pStart = 1000, cStart = 2000;         // ms: walking starts
    const float pSpeed = 46.0f, cSpeed = sc.chaser ? 40.0f : 36.0f, beltSpeed = 30.0f;
    auto onBelt = [&](float x) { return sc.trap == 1 && x >= kSceneBeltX && x <= kSceneBeltX + 64; };

    // --- movement ------------------------------------------------------------------
    const bool p1 = sc.who != 1, p2 = sc.who != 0;
    const float pStart2 = sc.who == 2 ? pStart + 420 : pStart;    // together: player 2 just behind
    if (p1 && t >= pStart && !sc.pEnter) {
        sc.px += (pSpeed + (onBelt(sc.px) ? beltSpeed : 0)) * dt;
        if (sc.px >= pTarget) { sc.px = pTarget; sc.pEnter = now; }
    }
    if (p2 && t >= pStart2 && !sc.pEnter2) {
        sc.px2 += (pSpeed + 1.5f + (onBelt(sc.px2) ? beltSpeed : 0)) * dt;
        if (sc.px2 >= pTarget) { sc.px2 = pTarget; sc.pEnter2 = now; }
    }
    float last = std::min(p1 ? sc.px : 1e9f, p2 ? sc.px2 : 1e9f);    // the player behind
    // trapdoor: opens once the players are past it, the chaser falls in when it is over the
    // hole (the figures walk in the middle of the walkway depth, where the hole is 3 px further
    // right than at the front edge: box x 4..20 -> about 9..19 from the trapdoor position)
    const float trapL = kSceneTrapX + 9.0f, trapR = kSceneTrapX + 19.0f;
    if (sc.trap == 2 && !sc.trapOpenAt && last > trapR + 8)
        sc.trapOpenAt = now;
    int trapState = 0;
    if (sc.trapOpenAt)
        trapState = std::min(7, (int)((now - sc.trapOpenAt) / 55));
    if (t >= cStart && !sc.cEnter && !sc.falling) {
        sc.cx += (cSpeed + (onBelt(sc.cx) ? beltSpeed : 0)) * dt;
        if (trapState >= 5 && sc.cx >= trapL && sc.cx <= trapR) { sc.falling = true; sc.fallAt = now; }
        if (sc.cx >= pTarget) { sc.cx = pTarget; sc.cEnter = now; }
    }

    // --- walkway, doors, elements ------------------------------------------------------
    for (int c = 1; c <= 38; ++c) {
        int id = c == 1 ? 27 : c == 38 ? 29 : 28;
        std::ostringstream n; n << "gfx_" << id;
        if (sTexture *tx = textureGet(n.str(), 8 * S, 8 * S, sc.walkCol))
            blit(tx, (BMP_X + c * 8) * S, (BMP_Y + kSceneWalkY) * S);
    }
    for (int d = 0; d < 2; ++d) {
        if (sTexture *tx = textureGet("gfx_6", 40 * S, 32 * S, -1))
            blit(tx, (BMP_X + kSceneDoorX[d]) * S, (BMP_Y + kSceneWalkY - 32) * S);
        uint32_t open = d == 0 ? 0 : 2400;            // the right door opens as the player comes
        sObject o;
        o.type = "porta"; o.index = d; o.cellX = kSceneDoorX[d] / 8; o.py = kSceneWalkY - 32;
        o.seq = 0; o.tint = sc.doorCol[d];
        o.state = t < open ? 0 : t < open + 800 ? 1 : 2;
        o.changed = t >= open ? sc.t0 + open : 0;
        if (mLayers.count(o.type))
            objectLayers(o, false, S);
    }
    auto drawObj = [&](const char *type, int x, int state) {
        if (!mObjectRules.count(type)) return;
        const sObjectRule &r = mObjectRules[type];
        std::ostringstream n; n << type << "_" << state;
        if (sTexture *tx = textureGet(n.str(), r.w * S, r.h * S, -1))
            blit(tx, (BMP_X + x + r.dx) * S, (BMP_Y + kSceneWalkY + r.dy) * S);
    };
    if (sc.trap == 1)
        drawObj("nastro", kSceneBeltX, 2 * 4 + (int)((t / 80) % 4));
    if (sc.trap == 2)
        drawObj("botola", kSceneTrapX, trapState);

    // --- figures -------------------------------------------------------------------------
    auto figure = [&](bool player, float x, uint32_t enter, float startMs, bool fall, int tint) {
        int frame = (int)((t / 110) % 4);
        static const int pl[4] = { 3, 4, 5, 4 };
        int base = player ? 3 : sc.chaser ? 132 : 78;
        int id = player ? pl[frame] : base + (frame == 3 ? 1 : frame);
        std::ostringstream n; n << "spr_" << id;
        {                                             // the 8 poses of the smooth walk, by distance
            // (0.53.2) the same cycle length as in the game (Frankenstein: 12 px; it was 8
            // here, which made his feet slide: user, better in the game than in the title)
            // (0.59.1) the player too, with the new walk cycle (12 px as in the game)
            const float cyc = (player || base == 132) ? 12.0f : 8.0f;
            int pose = ((int)std::floor(x * 8.0f / cyc)) % 8;
            if (pose < 0) pose += 8;
            std::ostringstream c; c << "spr_" << base << "_c" << pose;
            if (textureGet(c.str(), 24, 21, -1)) { n.str(""); n << c.str(); }
        }
        float scale = 1.0f, alpha = 1.0f, y = kSceneFeet;
        if (t < startMs) {                            // coming out of the left door
            float k = (t - (startMs - 300)) / 300.0f;
            if (k <= 0) return;
            alpha = k; scale = 0.7f + 0.3f * k; y -= 2.0f * (1 - k);
        }
        if (enter) {                                  // into the right door, away into the tunnel
            float k = (now - enter) / 700.0f;
            if (k >= 1) return;
            alpha = 1 - k; scale = 1 - 0.45f * k; y -= 3.0f * k;
        }
        int clip = -1, clipEnd = -1;
        if (fall) {
            // through the hole: hidden while it passes the walkway, then seen falling on below
            // it into the dark, fading out over about two figure heights
            float ft = (now - sc.fallAt) / 1000.0f;
            y += 0.5f * 420.0f * ft * ft;
            clip = kSceneWalkY + 5;
            clipEnd = kSceneWalkY + 9;
            float below = y - 20 - (kSceneWalkY + 9);           // head under the walkway
            if (below > 0) alpha *= std::max(0.0f, 1.0f - below / 34.0f);
            if (alpha <= 0.01f) return;
        }
        std::string img = n.str();
        if (player) {
            std::string p2 = playerImage(img, tint);
            if (p2 != img && textureGet(p2, 24 * mScale, 21 * mScale, tint)) img = p2;
        }
        sceneSprite(img, x, y, 24, 21, scale, alpha, clip, tint, clipEnd);
    };
    figure(false, sc.cx, sc.cEnter, cStart, sc.falling, -1);
    if (p2) figure(true, sc.px2, sc.pEnter2, pStart2, false, mPlayerCol[1]);
    if (p1) figure(true, sc.px, sc.pEnter, pStart, false, mPlayerCol[0]);
}

void cHDRenderer::objectLayers(const sObject &pObj, bool pFront, int S) {
    const sObjectRule &r = mObjectRules[pObj.type];
    const auto &layers = mLayers[pObj.type];
    uint32_t now = SDL_GetTicks();
    for (const auto &l : layers) {
        if (l.front != pFront)
            continue;
        // (0.49.0) Frankenstein's coffin with the monster asleep in it: states + 2
        const int state = pObj.state + (pObj.sleeper ? 2 : 0);
        if (!l.states.empty() && std::find(l.states.begin(), l.states.end(), state) == l.states.end())
            continue;
        if (l.cond == 4) {
            // now and then, for a moment (the sleeping monster opens his eyes)
            mAnimObjects = true;
            if ((now + (uint32_t)pObj.index * 2311u) % 7300u >= 700u) continue;
        }
        bool pinged = pObj.ping != 0 && now - pObj.ping <= 150;
        // in front of the sprites the "presence" layers (the booth frame) follow where the
        // figure is, not the game's collision, which ends as soon as the player leaves the
        // chamber: otherwise he jumps in front of the pilaster and the side of the booth
        if (pFront && pObj.inside) pinged = true;
        if ((l.cond == 1 && !pinged) || (l.cond == 3 && pinged))
            continue;
        std::ostringstream n; n << pObj.type << "_" << l.name;
        if (l.cond == 2) {
            // played once after the last change of state or colour
            if (pObj.changed == 0) continue;
            uint32_t f = (uint32_t)((now - pObj.changed) * l.fps / 1000.0f);
            if (f >= (uint32_t)l.frames) continue;
            mAnimObjects = true;
            n << "_f" << f;
        } else if (l.frames > 1) {
            mAnimObjects = true;
            // each object has its own phase, so that lights do not pulse all together
            uint32_t phase = mSyncTypes.count(pObj.type) ? 0u : pObj.index * 377u;
            uint32_t f = (uint32_t)((now + phase) * l.fps / 1000.0f) % (uint32_t)l.frames;
            n << "_f" << f;
        }
        sTexture *t = textureGet(n.str(), r.w * S, r.h * S, -1);
        if (!t)
            continue;
        uint32_t rgb = (l.colour && pObj.tint >= 0) ? mLampRgb[pObj.tint & 15] : 0xFFFFFFFFu;
        blitBlend(t, (BMP_X + pObj.cellX * 8 + r.dx) * S, (BMP_Y + pObj.py + r.dy) * S, l.mode, rgb);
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
    d = pxOverF(d, pRgb, pA);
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

static double perfMs(uint64_t pFrom) {
    return (double)(SDL_GetPerformanceCounter() - pFrom) * 1000.0 / (double)SDL_GetPerformanceFrequency();
}

void cHDRenderer::compose(cScreenSurface *pSurface, cScreenSurface *pBitmap, const uint8_t *pBitmapMemory,
                          const uint8_t *pColorData, const uint8_t *pColorRam,
                          cSprite **pSprites, const std::vector<sBackgroundColor> &pBackground, bool pTextScreen) {
    static const bool perfEnv = getenv("DRCREEP_PERF") != nullptr;
    if (perfEnv && !mPerfT0) { mPerfOn = true; mPerfT0 = SDL_GetTicks(); }
    kitPreloadStep(4);                  // (0.72.0) the next room's pictures, a few ms a frame
    if (!mPerfOn) {
        composeFrame(pSurface, pBitmap, pBitmapMemory, pColorData, pColorRam, pSprites, pBackground, pTextScreen);
        return;
    }
    const uint64_t t0 = SDL_GetPerformanceCounter();
    mPerfMark = 0;
    composeFrame(pSurface, pBitmap, pBitmapMemory, pColorData, pColorRam, pSprites, pBackground, pTextScreen);
    mPerfAcc[0] += perfMs(t0);
    if (mPerfMark) mPerfAcc[2] += perfMs(mPerfMark);
    ++mPerfN;
}

void cHDRenderer::composeFrame(cScreenSurface *pSurface, cScreenSurface *pBitmap, const uint8_t *pBitmapMemory,
                               const uint8_t *pColorData, const uint8_t *pColorRam,
                               cSprite **pSprites, const std::vector<sBackgroundColor> &pBackground, bool pTextScreen) {
    const int S = mScale;
    mFrameW = (int)pSurface->GetWidth() * S;
    mFrameH = (int)pSurface->GetHeight() * S;
    mFrame.assign((size_t)mFrameW * mFrameH, 0xFF000000u);
    mHintRects.clear();                 // (0.78.3) filled again by this frame's hint bar, if any
    mTouchChips.clear();
    mGpuFrame = sHDSettings::get().gpuOn();
    mGpuBgShown = false;

    // Screens drawn entirely in HD
    if (mCredits) {
        creditsDraw(S);
        return;
    }
    if (mDialogOn && mFontBody.ok && mFontTitle.ok) {
        dialogDraw(S);
        return;
    }
    if (mBivioOn && mFontBody.ok && mFontTitle.ok) {
        bivioDraw(S);
        return;
    }
    if (pTextScreen && mMenuOn && mFontBody.ok && mFontTitle.ok) {
        menuDraw(S);
        return;
    }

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

    // Castle escape: full window night landscape (fuga_sfondo.png) in place of the road bands
    sTexture *escapeBg = mEscapeMode ? textureGet("fuga_sfondo", 366 * S, 272 * S, -1) : nullptr;
    if (escapeBg)
        blit(escapeBg, 8 * S, 15 * S);

    // Raster background bands (intro)
    if (!introBg && !escapeBg)
    for (const auto &b : pBackground)
        for (int y = b.mStart; y < b.mStop; ++y)
            fillBlock(BMP_X * S, y * S, ((int)pSurface->GetWidth() - 26 - 20) * S, S, palColor(b.mColor));

    // Title screen: full window picture (titolo_schermo.png, the whole visible area 366x272
    // from (8,15), as cScreen presents it), else the picture in the C64 screen area
    if (mTitleMode) {
        if (sTexture *t = textureGet("titolo_schermo", 366 * S, 272 * S, -1)) {
            blit(t, 8 * S, 15 * S);
            if (mPressKey) {
                // (0.61.0) flashing while the opening music plays (fade in and out, 1.6 s)
                float ph = (SDL_GetTicks() % 1600) / 1600.0f;
                float a = 0.5f - 0.5f * std::cos(ph * 6.2831853f);
                label(mFontBody, 2, cHDTouch::get().enabled() ? "Tap the screen" : "Press any key", 0xEDE3CC, 183, 236, 10, 1, 0.15f + 0.85f * a);
#ifdef __EMSCRIPTEN__
                // (web) the page starts as a window: tell how to fill the screen (not once full)
                if (!EM_ASM_INT({ return document.fullscreenElement ? 1 : 0; }))
                    label(mFontBody, 2, "Press F10 to go full screen", 0xC8BCA4, 183, 250, 7, 1, 0.9f);
#endif
                mGaitUntil = SDL_GetTicks() + 60;                 // keep redrawing
            } else if (mIntroHints)
                hintBar(S, 0);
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
    const uint64_t kitT0 = mPerfOn ? SDL_GetPerformanceCounter() : 0;
    const bool kitOk = mRoomMode && !escapeBg && kitDraw(S);
    if (mPerfOn) mPerfAcc[1] += perfMs(kitT0);
    if (mRoomMode && !escapeBg && !kitOk) {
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
    std::map<const sStamp *, sTexture *> tails;       // walkway pieces: the previous slab's tail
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
    if (!mTitleMode && !introBg) {             // (intro title: the scene replaces the doors)
        for (const auto &h : mHoles) {
            std::ostringstream name; name << "buco_" << h.id;
            if (sTexture *tex = textureGet(name.str(), h.w * 8 * S, h.h * S, -1))
                draws.push_back({ &h, tex });
        }
        // (0.56.0) middle walkway pieces (gfx 28) still on screen, without an erase mask (pole
        // holes): a slab design is split between two pieces (head in one, tail in the next), so
        // only a slab whose two pieces are both whole middle pieces of the same walkway may get a
        // decorated design; next to an end piece (two walkways often meet end to end), a ladder
        // or a hole it stays plain, or its decoration would be cut along the joint
        std::set<std::pair<int, int>> slabMid;
        for (const auto &s : mStamps) {
            if (s.ch >= 0 || s.id != 28 || s.w != 1 || !mSlabGfx.count(s.id)) continue;
            if (!stampValid(s, pBitmapMemory)) continue;
            bool holed = false;
            for (int r = 0; r < s.h && !holed; ++r) {
                int y = s.py + r;
                if (y >= 0 && y < 200 && s.cellX >= 0 && s.cellX < 40 && mHoleMap[y * 40 + s.cellX]) holed = true;
            }
            if (!holed) slabMid.insert({ s.cellX, s.py });
        }
        for (const auto &s : mStamps) {
            if (s.ch >= 0)
                continue;                       // characters: see textRuns
            if (escapeBg && s.label.empty())    // the castle's crowns: not drawn (0.53.0, user)
                continue;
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
            sTexture *tex = nullptr;
            if (tint >= 0) {
                // walkway material of this room colour (its own textures, not tinted)
                auto mr = mMaterials.find(tint);
                if (mr != mMaterials.end()) {
                    std::ostringstream mn; mn << name.str() << "_" << mr->second;
                    if (textureGet(mn.str(), s.w * 8 * S, s.h * S, -1)) {
                        name.str(mn.str());
                        tint = -1;
                    }
                }
            }
            auto vr = mVariantsGfx.find(s.id);
            auto sl = mSlabGfx.find(s.id);
            if (vr != mVariantsGfx.end() && sl != mSlabGfx.end()) {
                // walkway slabs: one design per slab, the same hash for all the pieces of a row
                auto design = [&](int cx) {
                    uint32_t h = (uint32_t)(cx + 64) * 73856093u ^ (uint32_t)(s.py + 256) * 19349663u ^ 28u * 83492791u;
                    h ^= h >> 13; h *= 0x5bd1e995u; h ^= h >> 15;
                    int n = (int)vr->second;
                    if (n > kSlabPlain && !(slabMid.count({ cx, s.py }) && slabMid.count({ cx + 1, s.py })))
                        n = kSlabPlain;         // plain designs only (see slabMid)
                    return (int)(h % (uint32_t)n);
                };
                auto variant = [&](int k) {
                    std::ostringstream vn; vn << name.str();
                    if (k > 0) vn << "_v" << k;
                    return textureGet(vn.str(), s.w * 8 * S, s.h * S, tint);
                };
                int k = design(s.cellX), kp = design(s.cellX - 1);
                tex = variant(sl->second == 2 ? kp : k);
                if (tex && sl->second == 1 && kp != k)
                    if (sTexture *tt = variant(kp)) tails[&s] = tt;
            } else if (vr != mVariantsGfx.end()) {
                // the same piece at the same place always gets the same variant (no flicker)
                uint32_t h = (uint32_t)(s.cellX + 64) * 73856093u ^ (uint32_t)(s.py + 256) * 19349663u ^ (uint32_t)s.id * 83492791u;
                h ^= h >> 13; h *= 0x5bd1e995u; h ^= h >> 15;
                int k = (int)(h % (uint32_t)vr->second);
                if (k > 0) {
                    std::ostringstream vn; vn << name.str() << "_v" << k;
                    tex = textureGet(vn.str(), s.w * 8 * S, s.h * S, tint);
                }
            }
            if (!tex)
                tex = textureGet(name.str(), s.w * 8 * S, s.h * S, tint);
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

    // Intro title: if the castle name and "press action or menu" were not recorded as text
    // (their stamps lost), rebuild the two lines from the C64 pixels so they never fall back to
    // the C64 font
    if (introBg && mFontBody.ok && mFontTitle.ok && !mIntroLines.empty() &&
        std::none_of(runs.begin(), runs.end(), [](const sTextRun &r) { return r.y >= 136; })) {
        const uint8_t *bm = pBitmap->GetSurfaceBuffer();
        const int bw = (int)pBitmap->GetWidth();
        size_t line = 0;
        for (int y = 136; y < 200 && line < mIntroLines.size();) {
            auto rowHas = [&](int yy) { for (int x = 0; x < 320; ++x) { uint8_t c = bm[yy * bw + x]; if (c && c < 16) return true; } return false; };
            if (!rowHas(y)) { ++y; continue; }
            int y0 = y; while (y < 200 && rowHas(y)) ++y;
            int x0 = 320, x1 = 0, hist[16] = {0};
            for (int yy = y0; yy < y; ++yy)
                for (int x = 0; x < 320; ++x) {
                    uint8_t c = bm[yy * bw + x];
                    if (!c || c >= 16) continue;
                    x0 = std::min(x0, x); x1 = std::max(x1, x); ++hist[c];
                }
            int col = (int)(std::max_element(hist + 1, hist + 16) - hist);
            sTextRun r{ x0 & ~7, y0 & ~7, ((x1 >> 3) + 1) * 8 - (x0 & ~7), (((y - 1) | 7) + 1) - (y0 & ~7), col, 2, mIntroLines[line++], {}, true };
            r.cols.assign(r.text.size(), (uint8_t)col);
            for (int yy = r.y; yy < std::min(200, r.y + r.h); ++yy)
                for (int x = r.x; x < r.x + r.w; ++x) mCover[yy * 320 + x] = 1;
            runs.push_back(r);
            y = std::max(y, r.y + r.h);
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
            if (y >= 32 && y < 136) continue;       // logo, doors, byline: background and scene
            for (int x = 0; x < 320; ++x) {
                uint8_t c = bmp[y * pBitmap->GetWidth() + x];
                if (c && c < 16 && !mCover[y * 320 + x]) col[y * 320 + x] = c;
            }
        }
        smoothPixels(col);
    } else if (!escapeBg)                      // (escape: only the text, in HD)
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
        auto tl = tails.find(d.first);
        if (tl != tails.end())
            blitSlab(d.second, tl->second, (BMP_X + d.first->cellX * 8) * S, (BMP_Y + d.first->py) * S, S);
        else if (d.first->id >= 81 && d.first->id <= 87)
            blit(keyTexture(d.first->id, d.second, (BMP_X + d.first->cellX * 8) * S, (BMP_Y + d.first->py) * S),
                 (BMP_X + d.first->cellX * 8) * S, (BMP_Y + d.first->py) * S);
        else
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
    mAnimObjects = false;
    if (introBg)
        introSceneDraw(S);
    else {
    // layered objects (teleport booths and receivers) from the bottom of the room up: in a
    // column of booths the upper one covers the beacon of the one below, instead of the beacon
    // being drawn over the base of the upper booth
    // Frankenstein asleep (sprite 143, placed on the coffin's origin + 7 rows) is drawn by
    // the coffin's own layers
    for (auto &o : mObjects) {
        o.sleeper = false;
        if (o.type != "bara") continue;
        int ox = BMP_X + o.cellX * 8, oy = BMP_Y + o.py;
        for (int i = 0; i < 8; ++i) {
            cSprite *sp = pSprites[i];
            if (sp && sp->_rEnabled && sp->_surface && sp->mImageID == 143 &&
                std::abs((int)sp->mX - ox) < 12 && std::abs((int)sp->mY - oy - 7) < 12)
                o.sleeper = true;
        }
    }
    std::vector<const sObject *> layered;
    for (const auto &o : mObjects)
        if (mLayers.count(o.type)) layered.push_back(&o);
    std::stable_sort(layered.begin(), layered.end(),
                     [](const sObject *a, const sObject *b) { return a->py > b->py; });
    for (const sObject *o : layered) {
        mAnimObjects = true;              // time-driven layers (presence, changes, pulses)
        objectLayers(*o, false, S);
    }
    for (const auto &o : mObjects) {
        if (mLayers.count(o.type)) continue;
        const sObjectRule &r = mObjectRules[o.type];
        std::ostringstream n; n << o.type << "_" << o.state;
        sTexture *t = textureGet(n.str(), r.w * S, r.h * S, o.tint);
        if (!t) t = textureGet(o.type, r.w * S, r.h * S, o.tint);
        if (t) blit(t, (BMP_X + o.cellX * 8 + r.dx) * S, (BMP_Y + o.py + r.dy) * S);
    }
    // The ends of a conveyor belt cover a triangle of the next walkway slab (they follow its
    // oblique seam): a ladder standing there (40, 43, and 41 / 44 with their slab) is drawn
    // again over the belt, so the belt does not run over the ladder
    for (const auto &o : mObjects) {
        if (o.type != "nastro") continue;
        const sObjectRule &r = mObjectRules[o.type];
        int bx0 = o.cellX * 8 + r.dx - 8, bx1 = o.cellX * 8 + r.dx + r.w + 8;
        int by0 = o.py + r.dy, by1 = o.py + r.dy + r.h;
        for (auto &d : draws) {
            int id = d.first->id;
            if (d.first->hole || !(id == 40 || id == 41 || id == 43 || id == 44)) continue;
            int x0 = d.first->cellX * 8, x1 = x0 + d.first->w * 8;
            int y0 = d.first->py, y1 = y0 + d.first->h;
            if (x1 <= bx0 || x0 >= bx1 || y1 <= by0 || y0 >= by1) continue;
            blit(d.second, (BMP_X + x0) * S, (BMP_Y + y0) * S);
        }
    }
    // (0.49.3) The mummy tomb's HD box reaches 8 rows above the original image (its top face):
    // where a walkway runs just above the tomb, the walkway pieces there are drawn again over it
    for (const auto &o : mObjects) {
        if (o.type != "tomba") continue;
        const sObjectRule &r = mObjectRules[o.type];
        int bx0 = o.cellX * 8 + r.dx, bx1 = bx0 + r.w;
        int by0 = o.py + r.dy, by1 = o.py + r.dy + r.h;
        for (auto &d : draws) {
            int id = d.first->id;
            // (0.57.0) the ankh next to the tomb (68) too: the tomb's right side face covered
            // half of it (Parthenia 10), and it is the switch the player has to reach
            if (d.first->hole || !(mSlabGfx.count(id) || id == 41 || id == 44 || id == 68)) continue;
            int x0 = d.first->cellX * 8, x1 = x0 + d.first->w * 8;
            int y0 = d.first->py, y1 = y0 + d.first->h;
            if (x1 <= bx0 || x0 >= bx1 || y1 <= by0 || y0 >= by1) continue;
            if (id != 68 && y1 > o.py + 2) continue;     // only the walkways above the tomb
            // (0.56.0) with the previous slab's tail, as in the first pass (a plain blit put the
            // head design over the whole piece and cut the slab decorations above the tomb)
            auto tl = tails.find(d.first);
            if (tl != tails.end())
                blitSlab(d.second, tl->second, (BMP_X + x0) * S, (BMP_Y + y0) * S, S);
            else
                blit(d.second, (BMP_X + x0) * S, (BMP_Y + y0) * S);
        }
    }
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
        // (0.56.3) paragraphs printed from the left edge of the room (column 0, e.g. the
        // tutorial texts) touch the room's left border: they get a left margin
        std::map<int, int> groupMinX;
        for (size_t i = 0; i < runs.size(); ++i) {
            auto it = groupMinX.find(root((int)i));
            groupMinX[root((int)i)] = it == groupMinX.end() ? runs[i].x : std::min(it->second, runs[i].x);
        }
        std::map<int, bool> groupCentred;
        for (size_t i = 0; i < runs.size(); ++i) {
            const sTextRun &r = runs[i];
            bool c = r.x >= 8 && std::abs(r.x - (320 - (r.x + r.w))) <= 16;
            auto it = groupCentred.find(root((int)i));
            groupCentred[root((int)i)] = (it == groupCentred.end() ? true : it->second) && c;
        }
        // (0.77.0) the C64 texts in the chosen language: a paragraph as a whole, else line by line
        std::vector<std::string> trText(runs.size());
        std::vector<bool> trDone(runs.size(), false);
        if (hdLang::italian()) {
            std::map<int, std::vector<int>> members;
            for (size_t i = 0; i < runs.size(); ++i) members[root((int)i)].push_back((int)i);
            for (auto &m : members) {
                std::vector<std::string> lines, out;
                std::vector<int> widths;
                size_t widest = 0;
                for (int i : m.second) widest = std::max(widest, runs[i].text.size());
                for (int i : m.second) {
                    lines.push_back(runs[i].text);
                    widths.push_back((int)widest);   // every line as wide as the paragraph
                }
                if (hdLang::c64Paragraph(lines, widths, out)) {
                    for (size_t k = 0; k < m.second.size(); ++k) { trText[m.second[k]] = out[k]; trDone[m.second[k]] = true; }
                    continue;
                }
                for (int i : m.second)
                    if (hdLang::c64Line(runs[i].text, trText[i])) trDone[i] = true;
            }
        }
        // (0.77.0) a translated paragraph in one size: the size of its fullest line; its lines
        // may use the width of the widest one (they are spread over the whole paragraph)
        std::map<int, int> groupMaxW;
        for (size_t i = 0; i < runs.size(); ++i)
            if (trDone[i] && !groupCentred[root((int)i)]) groupMaxW[root((int)i)] = std::max(groupMaxW[root((int)i)], runs[i].w);
        std::map<int, int> groupPx;
        for (size_t i = 0; i < runs.size(); ++i) {
            if (!trDone[i] || runs[i].font >= 2) continue;
            const int gr = root((int)i);
            int n = 0; for (size_t j = 0; j < runs.size(); ++j) if (root((int)j) == gr) ++n;
            if (n < 2) continue;
            const int margin = (!groupCentred[gr] && groupMinX[gr] < 4) ? kTextMargin * S : 0;
            const int boxW = (groupMaxW.count(gr) ? groupMaxW[gr] : runs[i].w) * S - margin;
            int px = (int)(runs[i].h * S * 1.15f);
            const int w = textWidth(mFontBody, 2, trText[i], px);
            if (w > boxW) px = px * boxW / w;
            auto it = groupPx.find(gr);
            groupPx[gr] = it == groupPx.end() ? px : std::min(it->second, px);
        }
        // (0.59.1) mean colour of the wall behind each paragraph, to keep its text readable
        std::map<int, std::array<float, 4>> groupWall;
        for (size_t i = 0; i < runs.size(); ++i) {
            const sTextRun &r = runs[i];
            auto &g = groupWall[root((int)i)];
            int y0 = (BMP_Y + r.y) * S, x0 = (BMP_X + r.x) * S;
            for (int yy = y0; yy < y0 + r.h * S && yy < mFrameH; yy += 2)
                for (int xx = x0; xx < x0 + r.w * S && xx < mFrameW; xx += 2) {
                    uint32_t p = seenAt(xx, yy);
                    g[0] += ((p >> 16) & 255) / 255.0f; g[1] += ((p >> 8) & 255) / 255.0f; g[2] += (p & 255) / 255.0f; g[3] += 1;
                }
        }
        bool capNext = true;
        for (size_t ri = 0; ri < runs.size(); ++ri) {
            const sTextRun &r = runs[ri];
            if (introBg && ((r.y >= 32 && r.y < 64) || (r.y >= 112 && r.y < 120)))
                continue;                       // the logo and the byline are in the background image
            if (introBg && r.y >= 136 && !mIntroLines.empty())
                continue;                       // (0.75.0) the castle plaque is drawn after the hint bar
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
            if (mScoresMode && !title && text == "...")
                text = "- - -";                    // an empty place in the best times
            if (text.find("RESTORE") != std::string::npos)      // the C64 RESTORE key is Esc here
                text.replace(text.find("RESTORE"), 7, "ESC");
            std::vector<uint8_t> srcCols = r.cols;
            if (trDone[ri]) {                   // (0.77.0) translated: already in its case
                text = (title || !mSentenceCase) ? hdLang::upper(trText[ri]) : trText[ri];
                capNext = true;
                // colours: word by word when the words are as many (e.g. "PRESS RETURN TO EXIT",
                // RETURN in another colour), else in proportion
                auto words = [](const std::string &s) {
                    std::vector<std::pair<size_t, size_t>> w; size_t i = 0;
                    while (i < s.size()) { while (i < s.size() && s[i] == ' ') ++i; size_t a = i;
                        while (i < s.size() && s[i] != ' ') ++i; if (i > a) w.push_back({ a, i }); }
                    return w; };
                const auto wo = words(r.text), wt = words(text);
                srcCols.assign(text.size(), r.cols.empty() ? (uint8_t)r.col : r.cols[0]);
                if (!r.cols.empty()) {
                    if (wo.size() == wt.size())
                        for (size_t k = 0; k < wt.size(); ++k)
                            for (size_t c = wt[k].first; c < text.size(); ++c)
                                srcCols[c] = r.cols[std::min(wo[k].first, r.cols.size() - 1)];
                    else
                        for (size_t c = 0; c < text.size(); ++c)
                            srcCols[c] = r.cols[std::min(r.cols.size() - 1, c * r.cols.size() / std::max<size_t>(1, text.size()))];
                }
            } else
            if (!title && mSentenceCase && !(mScoresMode && text.size() <= 3)) {   // initials stay capitals
                for (size_t i = 0; i < text.size(); ++i) {
                    char c = text[i];
                    if (c >= 'A' && c <= 'Z') {
                        bool word = (i == 0 || text[i - 1] == ' ') && (i + 1 == text.size() || text[i + 1] == ' ' || text[i + 1] == '\'');
                        bool name = false;
                        if (i == 0 || text[i - 1] == ' ')
                            for (const char *n : { "FRANKENSTEIN", "CREEP", "DOCTOR", "DR", "HOBBS", "ED", "ESC" }) {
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
            int margin = (!centered && groupMinX[gr] < 4) ? kTextMargin * S : 0;
            int boxW = ((trDone[ri] && groupMaxW.count(gr)) ? groupMaxW[gr] : r.w) * S - margin, boxH = r.h * S;
            int boxX = r.x;
            if (trDone[ri] && centered && !para) {     // (0.77.0) a translated centred line: wider, same centre
                const int half = std::min(r.x + r.w / 2, 320 - (r.x + r.w / 2)) - 8;
                if (half * 2 > r.w) { boxX = r.x + r.w / 2 - half; boxW = half * 2 * S; }
            }
            int px = (int)(boxH * (title ? (para ? 1.05f : 1.3f) : 1.15f));
            int ix0, iy0, ix1, iy1;
            stbtt_GetCodepointBox(fi, 'H', &ix0, &iy0, &ix1, &iy1);
            if (trDone[ri] && groupPx.count(gr)) px = std::min(px, groupPx[gr]);
            int w = textWidth(font, fontNo, text, px);
            if (w > boxW) { px = px * boxW / w; w = textWidth(font, fontNo, text, px); }
            float capH = iy1 * stbtt_ScaleForPixelHeight(fi, (float)px);
            int top = (BMP_Y + r.y) * S;
            int base = top + (int)((boxH + capH) / 2);
            int x = (BMP_X + r.x) * S + margin;
            if (centered) x = (BMP_X + boxX) * S + (boxW - w) / 2;
            const auto &gw = groupWall[gr];
            float wn = mRoomMode ? gw[3] : 0;        // (only on the room walls)
            float wr = wn ? gw[0] / wn : 0, wg = wn ? gw[1] / wn : 0, wb = wn ? gw[2] / wn : 0;
            auto dist = [&](float a, float b, float c) {
                return std::sqrt((a - wr) * (a - wr) * 0.9f + (b - wg) * (b - wg) * 1.2f + (c - wb) * (c - wb) * 0.6f); };
            // dark C64 colours are hard to read on the dark walls: lighten them
            std::vector<uint32_t> cols;
            if (srcCols.size() != text.size()) srcCols.resize(text.size(), srcCols.empty() ? (uint8_t)r.col : srcCols.back());
            for (uint8_t ci : srcCols) {
                uint32_t c = palColor(ci);
                float cr = ((c >> 16) & 255) / 255.0f, cg = ((c >> 8) & 255) / 255.0f, cb = (c & 255) / 255.0f;
                float lum = 0.3f * cr + 0.59f * cg + 0.11f * cb;
                if (lum < 0.55f) {
                    float k = (0.55f - lum) / (1.0f - lum);
                    cr += (1 - cr) * k; cg += (1 - cg) * k; cb += (1 - cb) * k;
                }
                // (0.59.1) too close to the wall colour (e.g. light green text on the green tiles
                // of the first tutorial room): the most distant of a few light, warm colours
                if (wn > 0 && dist(cr, cg, cb) < 0.75f) {
                    static const uint32_t alt[] = { 0xF4ECD8, 0xF2C870, 0xFFB0A0, 0xA8E0FF };
                    float best = -1;
                    for (uint32_t a : alt) {
                        float ar = ((a >> 16) & 255) / 255.0f, ag = ((a >> 8) & 255) / 255.0f, ab = (a & 255) / 255.0f;
                        float d = dist(ar, ag, ab);
                        if (d > best) { best = d; cr = ar; cg = ag; cb = ab; }
                    }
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
        if (mScoresMode) boxH = std::min(boxH, 8 * S);    // a row of the list, like the initials
        int px = (int)(boxH * (mScoresMode ? 1.15f : 1.45f));
        int w = textWidth(mFontBody, 2, l->label, px);
        if (w > boxW) { px = px * boxW / w; w = textWidth(mFontBody, 2, l->label, px); }
        int ix0, iy0, ix1, iy1;
        stbtt_GetCodepointBox(fi, '0', &ix0, &iy0, &ix1, &iy1);
        float capH = iy1 * stbtt_ScaleForPixelHeight(fi, (float)px);
        int base = (BMP_Y + l->py) * S + (int)((boxH + capH) / 2);
        int x = (BMP_X + l->cellX * 8) * S + (mScoresMode ? 0 : (boxW - w) / 2);
        std::vector<uint32_t> cols(l->label.size(), 0xFFF2E8D0u);
        textDraw(mFontBody, 2, l->label, cols, x, base, px);
    }

    // Test aid: DRCREEP_LOG prints the player sprite position
    static const bool sLog = getenv("DRCREEP_LOG") != nullptr;
    static int sLogCount = 0;
    if (sLog && (++sLogCount % 5) == 0) {
        for (const auto &o : mObjects) {
            const sObjectRule &r = mObjectRules[o.type];
            printf("OBJ %s %d box %d %d %dx%d state %d\n", o.type.c_str(), o.index, BMP_X + o.cellX * 8 + r.dx, BMP_Y + o.py + r.dy, r.w, r.h, o.state);
        }
        for (int i = 0; i < 8; ++i)
            if (pSprites[i])
                printf("SPR %d img %d x %d y %d\n", i, pSprites[i]->mImageID, (int)pSprites[i]->mX, (int)pSprites[i]->mY);
        fflush(stdout);
    }

    // Death of the player: where it happened (first frame), the floor below for a fall
    if (mDeath.active && !mDeath.placed) {
        cSprite *sp = (mDeath.sprite >= 0 && mDeath.sprite < 8) ? pSprites[mDeath.sprite] : nullptr;
        if (!sp || !sp->_surface) {
            mDeath.active = false;
        } else {
            mDeath.placed = true;
            mDeath.x = sp->mX + 7.5f;                 // the figure is in columns 2..13 of the sprite
            mDeath.feetY = sp->mY + 20.0f;
            int id = sp->mImageID;
            mDeath.left = (id >= 0 && id <= 2) || id == 48 || id == 49;
            mDeath.floorY = mDeath.feetY;
            // (0.50.0) Frankenstein's bear hug: the frames show him on the left of the player;
            // his sprite (the nearest one walking, climbing or on a pole) is hidden meanwhile
            // (0.63.0) the same for the mummy winding its bandage (mummy sprites 69-80)
            if (mDeath.cause == "frankie" || mDeath.cause == "mummia_avvolge") {
                const bool mummy = mDeath.cause == "mummia_avvolge";
                float best = 1e9f;
                for (int j = 0; j < 8; ++j) {
                    cSprite *f = pSprites[j];
                    if (j == mDeath.sprite || !f || !f->_rEnabled || !f->_surface) continue;
                    if (mummy ? (f->mImageID < 69 || f->mImageID > 80) : (f->mImageID < 132 || f->mImageID > 142)) continue;
                    float d = std::fabs((float)f->mX - (float)sp->mX) + std::fabs((float)f->mY - (float)sp->mY);
                    if (d < best) { best = d; mDeath.other = j; }
                }
                if (mDeath.other >= 0)
                    mDeath.left = pSprites[mDeath.other]->mX > sp->mX;
            }
            if (mDeath.cause == "caduta") {
                int bx = (int)mDeath.x - BMP_X, by0 = (int)mDeath.feetY - BMP_Y + 10;
                int by = by0;
                for (; by < 200; ++by) {
                    if (by < 0) continue;
                    int hits = 0;
                    for (int dx = -3; dx <= 3; ++dx)
                        if (bx + dx >= 0 && bx + dx < 320 && mCover[by * 320 + bx + dx]) ++hits;
                    if (hits >= 4) break;
                }
                mDeath.floorY = (float)(std::min(by, 200) + BMP_Y);
                float d = std::max(0.0f, mDeath.floorY - mDeath.feetY);
                mDeath.fallTime = sqrtf(2.0f * d / 420.0f);
            }
        }
    }

    doorWalkUpdate(pSprites);

    if (mPerfOn) mPerfMark = SDL_GetPerformanceCounter();
    // Sprites (same order as cScreen::spriteDraw)
    sScreenPiece *pieces = pBitmap->screenPiecesGet();
    mBehindMask.assign((size_t)mFrameW * mFrameH, 0);
    // The force field sheet and its switched-off emitter (sprites 53 / 61 / 65) hang at the
    // back of the walkway: draw them before the figures, so a player walking under a
    // switched-off emitter stays in front of it (the game draws sprite 0 last)
    // (0.54.0) parts of sprites drawn again over the figures (front half of the force field)
    struct sFrontPart { sTexture *tex; int x, y; uint32_t flick; };
    std::vector<sFrontPart> frontParts;
    int order[8], nOrder = 0;
    auto isField = [&](int i) {
        cSprite *sp = pSprites[i];
        return sp && (sp->mImageID == 53 || sp->mImageID == 61 || sp->mImageID == 65);
    };
    for (int i = 7; i >= 0; --i) if (isField(i)) order[nOrder++] = i;
    for (int i = 7; i >= 0; --i) if (!isField(i)) order[nOrder++] = i;
    // (0.56.4) A figure sliding down a pole goes through the walkways the pole crosses: the part
    // of the walkway in front of the pole (below the slot, buco_37, and the front face) is kept
    // from before the sprites and put back over a figure in a pole pose (player 38,
    // Frankenstein 138), so the legs go into the hole instead of over the slab
    struct sPoleFront { int x, y, w, h; std::vector<uint32_t> px; };
    std::vector<sPoleFront> poleFronts;
    for (const auto &h : mHoles) {
        if (h.id != 37) continue;
        sPoleFront f;
        f.x = (BMP_X + h.cellX * 8) * S; f.w = h.w * 8 * S;
        f.y = (BMP_Y + h.py + h.h) * S;  f.h = kPoleFrontRows * S;
        if (f.x < 0 || f.y < 0 || f.x + f.w > mFrameW || f.y + f.h > mFrameH) continue;
        f.px.resize((size_t)f.w * f.h);
        for (int y = 0; y < f.h; ++y)
            memcpy(&f.px[(size_t)y * f.w], &mFrame[(size_t)(f.y + y) * mFrameW + f.x], f.w * sizeof(uint32_t));
        poleFronts.push_back(std::move(f));
    }
    for (int oi = 0; oi < nOrder; ++oi) {
        const int i = order[oi];
        cSprite *sp = pSprites[i];
        if (!sp || !sp->_rEnabled || !sp->_surface)
            continue;
        if (mDeath.active && mDeath.placed && (i == mDeath.sprite || i == mDeath.other))
            continue;                         // replaced by the death animation
        if (mWalk[i].active)
            continue;                         // replaced by the walk through the door
        int sw = (int)sp->_surface->GetWidth(), sh = (int)sp->_surface->GetHeight();
        sTexture *tex = nullptr;
        std::string texName;
        int ox = (int)sp->mX * S;                 // where the texture goes (frame px)
        // (0.63.0, redone in 0.66.2) the mummy out of its tomb. The game slides the lying
        // figure out of the niche (69-71), then moves the sprite down 2 px a step (72-74) and
        // jumps to the floor when the walk starts: drawn as it is, the figure hung in the air in
        // front of the stone. Now, from the first frame of 72, the renderer plays its own
        // sequence on a clock, placed against the niche's height (y0 = sprite y while lying):
        // the lying mummy drops to the walkway, sits up (spr_73_alto), kneels (spr_74_alto),
        // half rises (spr_75/78_alza2) and then walks
        int riseDrop = 0, riseLift = 0;
        float riseShadowY = -1.0f;
        {
            const int id = sp->mImageID, prev = mPrevImage[i];
            const uint32_t now = SDL_GetTicks();
            mPrevImage[i] = id;
            if (id >= 69 && id <= 71) {
                if (prev < 69 || prev > 74) mRiseY0[i] = (int)sp->mY;
                mRiseT0[i] = 0;
            } else if (id == 72 && (prev < 72 || prev > 74)) {
                if (mRiseY0[i] < 0) mRiseY0[i] = (int)sp->mY;
                mRiseT0[i] = now ? now : 1;
            } else if (id < 72 || id > 80) {
                mRiseT0[i] = 0;
            }
            if (mRiseT0[i] && mRiseY0[i] >= 0) {
                const uint32_t t = now - mRiseT0[i];
                const int y0 = mRiseY0[i], my = (int)sp->mY;
                const bool right = id >= 78;
                std::string name;
                int dropPx = 0;                      // engine px, added to the sprite's y
                int lift = 0;
                if (t < kRiseFallMs) {               // the lying figure falls from the niche
                    const float k = (float)t / kRiseFallMs;
                    name = "spr_74";
                    dropPx = 0;
                    riseDrop = (int)std::lround(((y0 - my) + kRiseDropPx * k * k) * S);
                } else if (t < kRiseFallMs + kRiseSitMs) {
                    name = "spr_73_alto"; lift = SPR_LIFT; dropPx = y0 + 12 - my;
                } else if (t < kRiseFallMs + 2 * kRiseSitMs) {
                    name = "spr_74_alto"; lift = SPR_LIFT; dropPx = y0 + 12 - my;
                } else if (t < kRiseFallMs + 3 * kRiseSitMs) {
                    name = right ? "spr_78_alza2" : "spr_75_alza2"; dropPx = y0 - 1 - my;
                } else {
                    mRiseT0[i] = 0;
                    mRiseY0[i] = -1;
                }
                if (!name.empty()) {
                    if ((tex = textureGet(name, sw * S, (sh + lift) * S, -1))) {
                        texName = name;
                        riseLift = lift;
                        if (t >= kRiseFallMs) riseDrop = dropPx * S;
                        riseShadowY = (float)(y0 + 19);
                        mGaitUntil = now + 60;
                    }
                }
            }
        }
        // smooth walk (mummy, Frankenstein): glide between the game's steps, pose by distance
        sGait &g = mGait[i];
        const int base = gaitBase(sp->mImageID);
        if (base >= 0 && !tex) {
            uint32_t now = SDL_GetTicks();
            float x = (float)sp->mX;
            if (g.base != base || std::fabs(x - g.toX) > 6.0f) {
                g.base = base; g.fromX = g.toX = g.drawX = x; g.t = g.last = now;
            } else if (x != g.toX) {
                // (0.53.2) the game's steps come at uneven times (the player: 2 px about every
                // 60 ms, now and then after only 25): gliding each step over the last interval
                // alone made the figure arrive early, stop and jump on (user: the walk in the
                // game was jerky, smooth in the title scene). The drawn figure now follows the
                // steps at their average speed
                uint32_t dt = now - g.t;
                if (dt >= 15 && dt <= 150)
                    g.avg = g.avg * 0.8f + dt * 0.2f;
                g.step = std::max(1.0f, std::fabs(x - g.toX));
                g.fromX = g.toX; g.toX = x; g.t = now;
            }
            {
                float fdt = (float)std::min<uint32_t>(50, now - g.last);
                g.last = now;
                float lag = g.toX - g.drawX, dist = std::fabs(lag);
                if (dist > 0.0f) {
                    // the average speed, kept about a step and a half behind the game: a little
                    // faster when further behind, slower when closer, so the uneven steps do not
                    // make it stop and start (only a figure the game stopped is caught up with)
                    float v = g.step / std::max(20.0f, g.avg);
                    float L = 1.5f * g.step;
                    float f = std::min(2.0f, std::max(0.6f, 1.0f + 0.35f * (dist - L) / L));
                    if (dist > 3.0f * g.step) f = 2.5f;
                    float move = v * fdt * f;
                    g.drawX = dist <= move ? g.toX : g.drawX + (lag > 0 ? move : -move);
                }
            }
            float d = g.drawX;
            if (now - g.t < 200 || g.drawX != g.toX) mGaitUntil = now + 60;
            ox = (int)std::lround(d * S);
            const bool player = base <= 3;
            // (0.49.0) the player covers a whole gait in 3 steps of 2 px (frames 3, 4, 5 and back
            // to 3): 8 poses over those 6 px; standing still, the game's own image
            // (0.49.1) Frankenstein's longer strides: his cycle covers 12 px
            // (0.59.1) the player's new SpriteCook walk (4 real poses, strides of about 7 px)
            // covers 12 px per cycle as Frankenstein: over 6 px the legs cycled too fast and
            // most poses were the same wide stride, so the figure seemed to slide in one frame
            const float cycle = (player || base == 132 || base == 135) ? 12.0f : 8.0f;
            // (0.50.1) the pose follows the drawn position itself (not a distance summed frame by
            // frame, which could stop growing and leave the figure sliding in one pose)
            int pose = ((int)std::floor(d * 8.0f / cycle)) % 8;
            if (pose < 0) pose += 8;
            if (!player || now - g.t < 150 || g.drawX != g.toX) {
                std::ostringstream name; name << "spr_" << base << "_c" << pose;
                texName = name.str();
                int tint = player && mTintSpr.count(sp->mImageID) ? (sp->_color & 15) : -1;
                if (tint >= 0) {
                    std::string p2 = playerImage(texName, tint);
                    if (p2 != texName && (tex = textureGet(p2, sw * S, sh * S, tint))) texName = p2;
                }
                if (!tex) tex = textureGet(texName, sw * S, sh * S, tint);
            }
            if (!tex) ox = (int)sp->mX * S;
        } else if (base < 0)
            g.base = -1;
        // force field (sprites 53 / 61): a flickering sheet of energy, frame and brightness by time
        uint32_t flick = 256;
        if (!tex && (sp->mImageID == 53 || sp->mImageID == 61)) {
            uint32_t now = SDL_GetTicks();
            uint32_t step = now / 45 + (uint32_t)i * 5;
            std::ostringstream name; name << "spr_53_f" << (step % 8);
            texName = name.str();
            // (0.54.0) the sheet crosses the walkway in depth, the figures walk in its middle:
            // its back half (_dietro) is drawn here, its front half (_davanti) over the figures
            sTexture *front = nullptr;
            if ((tex = textureGet(texName + "_dietro", sw * S, sh * S, -1)))
                front = textureGet(texName + "_davanti", sw * S, sh * S, -1);
            if (!tex)
                tex = textureGet(texName, sw * S, sh * S, -1);
            if (tex) {
                uint32_t h = (step * 2654435761u) >> 24;          // 0..255, changes every 45 ms
                flick = 190 + (h * 66) / 255;                     // 74%..100%
                if ((h & 31) == 0) flick = 120;                   // now and then a deeper dip
                mGaitUntil = now + 60;                            // keep composing while it is on screen
                if (front)
                    frontParts.push_back({ front, (int)sp->mX * S, (int)sp->mY * S, flick });
            }
        }
        // (0.49.2) Frankenstein on a pole or a ladder (138-142): drawn at the scale of his walk,
        // upright with his arms raised he is taller than the 21-row sprite; those images
        // (spr_ID_alto) have SPR_LIFT more rows on top, the feet staying on row 20
        int lift = riseLift;
        // (0.63.0) also the mummy sitting up and crouching in its tomb's niche (73, 74)
        if (!tex && ((sp->mImageID >= 138 && sp->mImageID <= 142) || sp->mImageID == 73 || sp->mImageID == 74)) {
            std::ostringstream name; name << "spr_" << sp->mImageID << "_alto";
            if ((tex = textureGet(name.str(), sw * S, (sh + SPR_LIFT) * S, -1))) {
                texName = name.str(); lift = SPR_LIFT;
            }
        }
        // (0.59.1, user) castle map arrow: it flashes (the game toggles its colour, which the HD
        // arrow did not show) and player 2 has an arrow of its own colour
        if (!tex && mMapMode && sp->mImageID >= 18 && sp->mImageID <= 21) {
            auto bc = mArrowColour.find(i);
            if (bc == mArrowColour.end()) bc = mArrowColour.emplace(i, sp->_color & 15).first;
            if ((sp->_color & 15) != bc->second)
                continue;                       // the dark half of the flash
            std::ostringstream name; name << "spr_" << sp->mImageID;
            texName = name.str();
            auto ap = mArrowPlayer.find(i);
            if (ap != mArrowPlayer.end() && ap->second == 1 && (tex = textureGet(texName + "_p2", sw * S, sh * S, -1)))
                texName += "_p2";
        }
        if (!tex && sp->mImageID >= 0) {
            int tint = mTintSpr.count(sp->mImageID) ? (sp->_color & 15) : -1;
            std::ostringstream name; name << "spr_" << sp->mImageID;
            texName = name.str();
            tex = nullptr;
            if (tint >= 0) {
                std::string p2 = playerImage(texName, tint);
                if (p2 != texName && (tex = textureGet(p2, sw * S, sh * S, tint))) texName = p2;
            }
            if (!tex) tex = textureGet(texName, sw * S, sh * S, tint);
        }
        // (0.55.0, user) a figure standing in a teleport booth is drawn lower, its feet on the
        // chamber's floor plate (the game keeps it on the walkway's middle line, which looked
        // like floating in the booth): eased in over the first pixels through the doorways
        int drop = 0;
        if (tex && (base >= 0 || (sp->mImageID >= 0 && sp->mImageID <= 5))) {
            float fx = ox / (float)S + footX(texName, tex) / S, fy = sp->mY + 20.0f;
            for (const auto &o : mObjects) {
                if (o.type != "cabina" || !mObjectRules.count(o.type)) continue;
                const sObjectRule &r = mObjectRules[o.type];
                float bx = (float)(BMP_X + o.cellX * 8 + r.dx), by = (float)(BMP_Y + o.py + r.dy);
                if (fy < by + 38 || fy > by + 48) continue;
                float k = std::min(fx - (bx + 4.0f), (bx + 31.0f) - fx) / 5.0f;
                if (k > 0) drop = std::max(drop, (int)std::lround(kBoothDrop * S * std::min(1.0f, k)));
            }
        }
        drop += riseDrop;
        // translucent shadow under the feet of the walking figures (player, mummy, Frankenstein)
        if (tex && riseShadowY >= 0)            // the mummy out of its tomb: on the walkway
            footShadow(ox / (float)S + footX(texName, tex) / S, riseShadowY, S);
        else if (tex && (base >= 0 || (sp->mImageID >= 0 && sp->mImageID <= 5)))
            footShadow(ox / (float)S + footX(texName, tex) / S, sp->mY + 20.0f + (drop - riseDrop) / (float)S, S);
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
                int dy = ((int)sp->mY - lift) * S + y + drop;
                if (dy < 0 || dy >= mFrameH) continue;
                for (int x = 0; x < tex->w; ++x) {
                    int dx = ox + x;
                    if (dx < 0 || dx >= mFrameW) continue;
                    uint32_t s = tex->px[(size_t)y * tex->w + x];
                    if (flick < 256)                      // premultiplied: scale every channel
                        s = ((((s >> 24) * flick) >> 8) << 24) | (((((s >> 16) & 255) * flick) >> 8) << 16) |
                            (((((s >> 8) & 255) * flick) >> 8) << 8) | (((s & 255) * flick) >> 8);
                    uint32_t a = s >> 24;
                    if (!a || hidden(dx / S, dy / S)) continue;
                    if (behind) mBehindMask[(size_t)dy * mFrameW + dx] = 1;
                    uint32_t &d = mFrame[(size_t)dy * mFrameW + dx];
                    if (a == 255) { d = s; continue; }
                    d = pxOver(d, (s >> 16) & 255, (s >> 8) & 255, s & 255, a);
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

    for (const auto &f : poleFronts) {
        bool onPole = false;
        for (int i = 0; i < 8 && !onPole; ++i) {
            cSprite *sp = pSprites[i];
            if (!sp || !sp->_rEnabled || !sp->_surface) continue;
            if (sp->mImageID != 38 && sp->mImageID != 138) continue;
            int sx0 = (int)sp->mX * S, sx1 = sx0 + (int)sp->_surface->GetWidth() * S;
            int sy0 = (int)sp->mY * S, sy1 = sy0 + (int)sp->_surface->GetHeight() * S + 9 * S;
            if (sx1 > f.x && sx0 < f.x + f.w && sy1 > f.y && sy0 - 9 * S < f.y + f.h) onPole = true;
        }
        if (!onPole) continue;
        for (int y = 0; y < f.h; ++y)
            memcpy(&mFrame[(size_t)(f.y + y) * mFrameW + f.x], &f.px[(size_t)y * f.w], f.w * sizeof(uint32_t));
    }

    for (const auto &w : mWalk)
        if (w.active)
            doorWalkDraw(w, S);

    // (0.72.0) safe room entry: a pale pulsing aura around a player who cannot be hit yet
    for (int i = 0; i < 8; ++i) {
        if (!mSafeUntil[i]) continue;
        const uint32_t now = SDL_GetTicks();
        if (now >= mSafeUntil[i]) { mSafeUntil[i] = 0; continue; }
        cSprite *sp = pSprites[i];
        if (!sp || !sp->_rEnabled || !sp->_surface) continue;
        mGaitUntil = now + 60;                        // keep redrawing while it lasts
        const float left = (mSafeUntil[i] - now) / 1000.0f;
        const float fade = std::min(1.0f, left / 0.4f);
        const float pulse = 0.55f + 0.45f * std::sin(now / 1000.0f * 12.0f);
        const float cx = (sp->mX + sp->_surface->GetWidth() * 0.5f) * S;
        const float cy = (sp->mY + sp->_surface->GetHeight() * 0.5f) * S;
        const float rx = 11.0f * S, ry = 17.0f * S, amp = 150.0f * fade * pulse;
        for (int y = (int)(cy - ry); y <= (int)(cy + ry); ++y) {
            if (y < 0 || y >= mFrameH) continue;
            const float ny = (y - cy) / ry;
            for (int x = (int)(cx - rx); x <= (int)(cx + rx); ++x) {
                if (x < 0 || x >= mFrameW) continue;
                const float nx = (x - cx) / rx, d = nx * nx + ny * ny;
                if (d >= 1.0f) continue;
                const float k = (1.0f - d) * (1.0f - d) * amp;
                uint32_t &p = mFrame[(size_t)y * mFrameW + x];
                const uint32_t r = std::min(255u, ((p >> 16) & 255) + (uint32_t)(k * 0.75f)),
                               g = std::min(255u, ((p >> 8) & 255) + (uint32_t)(k * 0.95f)),
                               b = std::min(255u, (p & 255) + (uint32_t)k);
                const uint32_t a = std::min(255u, (p >> 24) + (uint32_t)k);
                p = (a << 24) | (r << 16) | (g << 8) | b;
            }
        }
    }

    if (mDeath.active && mDeath.placed)
        deathDraw(pSprites, S);
    if (!mMonsterDeaths.empty())
        monsterDeathsDraw(S);
    if (!mMonsterFalls.empty())
        monsterFallsDraw(S);

    for (const auto &f : frontParts)
        for (int y = 0; y < f.tex->h; ++y) {
            int dy = f.y + y;
            if (dy < 0 || dy >= mFrameH) continue;
            for (int x = 0; x < f.tex->w; ++x) {
                int dx = f.x + x;
                if (dx < 0 || dx >= mFrameW) continue;
                uint32_t s = f.tex->px[(size_t)y * f.tex->w + x];
                if (f.flick < 256)
                    s = ((((s >> 24) * f.flick) >> 8) << 24) | (((((s >> 16) & 255) * f.flick) >> 8) << 16) |
                        (((((s >> 8) & 255) * f.flick) >> 8) << 8) | (((s & 255) * f.flick) >> 8);
                uint32_t a = s >> 24;
                if (!a) continue;
                uint32_t &d = mFrame[(size_t)dy * mFrameW + dx];
                d = pxOver(d, (s >> 16) & 255, (s >> 8) & 255, s & 255, a);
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
                dp = pxOver(dp, (s >> 16) & 255, (s >> 8) & 255, s & 255, a);
            }
        }
    }

    // Object layers in front of the sprites (glass, flashes). Teleport booth: a figure
    // standing in its volume (between the front face and the end of the side face, at the
    // height of the chamber) is behind the booth frame, seen only through the glass.
    for (auto &o : mObjects) {
        o.inside = false;
        if (o.type != "cabina" || !mObjectRules.count(o.type)) continue;
        const sObjectRule &r = mObjectRules[o.type];
        int bx = BMP_X + o.cellX * 8 + r.dx, by = BMP_Y + o.py + r.dy;
        for (int i = 0; i < 8 && !o.inside; ++i) {
            cSprite *sp = pSprites[i];
            if (!sp || !sp->_rEnabled || !sp->_surface) continue;
            float fx0 = sp->mX + 2.0f, fx1 = sp->mX + 14.0f;      // the figure: columns 2..13
            float fy1 = sp->mY + 21.0f;                             // its feet
            o.inside = fx1 > bx + 4 && fx0 < bx + 33 && fy1 > by + 26 && fy1 < by + 52;
        }
    }
    for (const auto &o : mObjects)
        if (mLayers.count(o.type))
            objectLayers(o, true, S);

    // (0.72.0) map key hints: a small golden key over the rooms where a key was seen and left
    if (mMapMode && !mMapHints.empty()) {
        const uint32_t now = SDL_GetTicks();
        mGaitUntil = now + 60;
        const float a = 0.65f + 0.35f * std::sin(now / 1000.0f * 4.0f);
        for (const auto &h : mMapHints) {
            // (roundRect takes visible-screen coordinates: the frame less 8, 15)
            const float cx = BMP_X - 8 + h.x + h.w * 0.5f, cy = BMP_Y - 15 + h.y + h.h * 0.5f;
            roundRect(cx - 5.5f, cy - 3.6f, cx + 5.5f, cy + 3.6f, 3.6f, 0x000000, 0.45f * a);   // shadow plate
            roundRect(cx - 4.6f, cy - 2.2f, cx - 0.2f, cy + 2.2f, 2.2f, 0xF2C760, a);          // bow
            roundRect(cx - 3.3f, cy - 0.9f, cx - 1.5f, cy + 0.9f, 0.9f, 0x3A2A10, a);          // hole
            roundRect(cx - 0.6f, cy - 0.6f, cx + 4.6f, cy + 0.6f, 0.5f, 0xF2C760, a);          // shaft
            roundRect(cx + 2.6f, cy + 0.2f, cx + 3.4f, cy + 2.0f, 0.3f, 0xF2C760, a);          // bit
            roundRect(cx + 3.8f, cy + 0.2f, cx + 4.6f, cy + 1.6f, 0.3f, 0xF2C760, a);
        }
    }

    if (escapeBg && !mEscapeStats.empty() && mFontBody.ok && mFontTitle.ok)
        escapeStatsDraw(S);

    // Keep the side borders clean, as the original blit does
    // (0.53.0) escape screen: the landscape fills the wider HD window and the player walks
    // across it until past its right edge, so only what lies outside that window is cleared
    if (escapeBg) {
        fillBlock(0, 0, 8 * S, mFrameH, 0xFF000000u);
        fillBlock((8 + 366) * S, 0, mFrameW - (8 + 366) * S, mFrameH, 0xFF000000u);
    } else {
        fillBlock(0, 0, BMP_X * S, mFrameH, 0xFF000000u);
        fillBlock((BMP_X + 320) * S, 0, mFrameW - (BMP_X + 320) * S, mFrameH, 0xFF000000u);
    }

    if (mIntroHints || introBg)              // (the intro title always shows the keys)
        hintBar(S, 0);
    if (introBg && !mIntroLines.empty() && mFontBody.ok && mFontTitle.ok)
        introPlaqueDraw(S);
    else if (mMapMode) {
        hintBar(S, 2);
        // (0.73.0, user) the save and load keys, also at the top right of the map
        if (mFontBody.ok && mFontTitle.ok) {
            const float y0 = 6.5f, y1 = 16.5f, ks = 5.6f, ts = 6.8f;
            struct K { const char *key, *text; } keys[2] = { { "F1", "Save" }, { "F2", "Load" } };
            float w[2][2], total = 0;
            const bool touch = cHDTouch::get().enabled();   // (0.78.0) chips without keys, tappable
            for (int i = 0; i < 2; ++i) {
                w[i][0] = touch ? -3.0f : textWidth(mFontTitle, 1, hdLang::T(keys[i].key), (int)(ks * S)) / (float)S + 5.2f;
                w[i][1] = textWidth(mFontBody, 2, hdLang::T(keys[i].text), (int)(ts * S)) / (float)S;
                total += w[i][0] + 3 + w[i][1] + (i ? 0 : 6);
            }
            float x = 328 - total;                  // inside the map (the C64 screen ends at x 336)
            roundRect(x - 4, y0 - 2, 332, y1 + 2, 3, 0x07060C, 0.72f);
            for (int i = 0; i < 2; ++i) {
                mHintRects.push_back({ x - 3, y0 - 4, x + w[i][0] + 3 + w[i][1] + 3, y1 + 4, keys[i].key });
                if (touch) {
                    roundRect(x - 3, y0 - 1.5f, x + w[i][1] + 3, y1 + 0.5f, 4, 0xE2B866, 0.9f);
                    roundRect(x - 2.4f, y0 - 0.9f, x + w[i][1] + 2.4f, y1 - 0.1f, 3.6f, 0x2A2433, 1.0f);
                    label(mFontBody, 2, keys[i].text, 0xEDE3CC, x, y1 - 3.0f, ts, 0);
                    x += w[i][1] + 9;
                    continue;
                }
                roundRect(x, y0, x + w[i][0], y1 - 1, 2.2f, 0xBFB39A, 1.0f);
                roundRect(x + 0.6f, y0 + 0.6f, x + w[i][0] - 0.6f, y1 - 1.8f, 1.8f, 0x2A2433, 1.0f);
                label(mFontTitle, 1, keys[i].key, 0xE2B866, x + w[i][0] / 2, y1 - 3.4f, ks, 1, 1.0f, false);
                label(mFontBody, 2, keys[i].text, 0xEDE3CC, x + w[i][0] + 3, y1 - 3.0f, ts, 0);
                x += w[i][0] + 3 + w[i][1] + 6;
            }
        }
    }
}

// (0.72.0) End of castle statistics: a dark panel on the escape screen (visible-screen
// coordinates, as roundRect and label take them)
void cHDRenderer::escapeStatsDraw(int S) {
    (void)S;
    const float x0 = 128, x1 = 262, top = 74, rh = 10.5f;
    // (0.77.2, user) no panel: the texts stand on the painted background, with their shadow
    label(mFontTitle, 1, "Castle statistics", 0xE2B866u, (x0 + x1) / 2, top + 12, 8.5f, 1);
    for (size_t i = 0; i < mEscapeStats.size(); ++i) {
        const float y = top + 25 + rh * i;
        label(mFontBody, 2, mEscapeStats[i].first, 0xEDE3CCu, x0 + 9, y, 7.2f, 0);
        label(mFontBody, 2, mEscapeStats[i].second, 0xFFFFFF, x1 - 9, y, 7.2f, 2);
    }
}

uint32_t cHDRenderer::seenAt(int pX, int pY) const {
    uint32_t d = mFrame[(size_t)pY * mFrameW + pX];
    const uint32_t a = d >> 24;
    if (a == 255 || !mGpuBgShown || !mKitTex) return d;
    const int bx = pX - 24 * mScale, by = pY - 50 * mScale;       // the backdrop's place (KIT_X, KIT_Y)
    if (bx < 0 || by < 0 || bx >= mKitTex->w || by >= mKitTex->h) return d;
    const uint32_t b = mKitTex->px[(size_t)by * mKitTex->w + bx], ia = 255 - a;
    return pxPack(255, ((d >> 16) & 255) + ((b >> 16) & 255) * ia / 255, ((d >> 8) & 255) + ((b >> 8) & 255) * ia / 255,
                  (d & 255) + (b & 255) * ia / 255);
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
    // the notice is drawn on the frame for this upload only, then the pixels are put back
    // (text screens are not composed again every frame)
    const bool toast = !mToast.empty() && SDL_GetTicks() - mToastT0 < mToastMs && mFontBody.ok;
    const bool pause = mPaused && mFontBody.ok && mFontTitle.ok;
    const uint64_t pt0 = mPerfOn ? SDL_GetPerformanceCounter() : 0;
    std::vector<uint32_t> keep;
    if (toast || pause || mPerfOn) keep = mFrame;
    if (pause) pauseDraw();
    if (toast) toastDraw();
    if (mPerfOn) perfDraw();
    SDL_UpdateTexture(mTexture, nullptr, mFrame.data(), mFrameW * 4);
    if (toast || pause || mPerfOn) mFrame.swap(keep);
    if (cHDTouch::get().enabled() && touchCrop()) {
        // (0.78.3, user) a phone screen is short: in the rooms only their 320x200 area (and a
        // margin) is shown, the black above and below is left out, so the room is larger
        pSrcX = 23; pSrcY = 47; pSrcW = 322; pSrcH = 205;
    }
    SDL_Rect src = { pSrcX * mScale, pSrcY * mScale, pSrcW * mScale, pSrcH * mScale };
    if (cHDTouch::get().enabled()) {
        // touch: the logical size follows what is shown, so it keeps its proportions
        const int vw = std::min(mFrameW, src.x + src.w) - std::max(0, src.x);
        const int vh = std::min(mFrameH, src.y + src.h) - std::max(0, src.y);
        int lw = 0, lh = 0;
        SDL_RenderGetLogicalSize(pRenderer, &lw, &lh);
        if (vw > 0 && vh > 0 && (lw != vw || lh != vh))
            SDL_RenderSetLogicalSize(pRenderer, vw, vh);
    }
    {   // what reaches the window: the source clipped to the frame, stretched over it (touch mapping)
        const int x0 = std::max(0, src.x), y0 = std::max(0, src.y);
        const int x1 = std::min(mFrameW, src.x + src.w), y1 = std::min(mFrameH, src.y + src.h);
        const float S = (float)mScale;
        mLastSrc[0] = x0 / S; mLastSrc[1] = y0 / S; mLastSrc[2] = (x1 - x0) / S; mLastSrc[3] = (y1 - y0) / S;
    }
    if (mGpuBgShown && mKitTex) {
        // (0.72.0) gpu mode: the room backdrop from the card's memory (sent again only when the
        // room or its look changes), the frame blended over it
        if (!mGpuBgTex || mGpuBgKey != mKitCacheKey) {
            if (mGpuBgTex) SDL_DestroyTexture(mGpuBgTex);
            mGpuBgTex = SDL_CreateTexture(pRenderer, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_STATIC, mKitTex->w, mKitTex->h);
            if (mGpuBgTex) {
                SDL_UpdateTexture(mGpuBgTex, nullptr, mKitTex->px.data(), mKitTex->w * 4);
#if SDL_VERSION_ATLEAST(2, 0, 12)
                SDL_SetTextureScaleMode(mGpuBgTex, SDL_ScaleModeLinear);
#endif
            }
            mGpuBgKey = mKitCacheKey;
        }
        // the frame's source rectangle, clipped to the frame (SDL clips it and stretches what is
        // left over the whole logical screen), so the backdrop is placed with that same mapping
        int lw = 0, lh = 0;
        SDL_RenderGetLogicalSize(pRenderer, &lw, &lh);
        if (lw <= 0 || lh <= 0) SDL_GetRendererOutputSize(pRenderer, &lw, &lh);
        const int cx0 = std::max(0, src.x), cy0 = std::max(0, src.y);
        const int cw = std::min(mFrameW, src.x + src.w) - cx0, ch = std::min(mFrameH, src.y + src.h) - cy0;
        const float kx = cw > 0 ? (float)lw / cw : 0, ky = ch > 0 ? (float)lh / ch : 0;
        SDL_FRect bg = { (24 * mScale - cx0) * kx, (50 * mScale - cy0) * ky, mKitTex->w * kx, mKitTex->h * ky };
        if (mGpuBgTex) SDL_RenderCopyF(pRenderer, mGpuBgTex, nullptr, &bg);   // (pause: darkened by the frame)
        SDL_SetTextureBlendMode(mTexture, mPremulBlend);
    } else
        SDL_SetTextureBlendMode(mTexture, SDL_BLENDMODE_NONE);
    SDL_RenderCopy(pRenderer, mTexture, &src, nullptr);
    if (mPerfOn) { mPerfAcc[3] += perfMs(pt0); ++mPerfFrames; }
}

// (0.72.0) The timing readout: averages over the last 2 s, recomputed every 2 s
void cHDRenderer::perfDraw() {
    const uint32_t now = SDL_GetTicks();
    if (!mPerfT0) mPerfT0 = now;
    if (now - mPerfT0 >= 2000) {
        const double n = std::max(1, mPerfN), f = std::max(1, mPerfFrames), sec = (now - mPerfT0) / 1000.0;
        char b[200];
        snprintf(b, sizeof b, "%.0f fps  compose %.1f ms (backdrop %.1f, sprites %.1f)  show %.1f ms  %dx%d",
                 f / sec, mPerfAcc[0] / n, mPerfAcc[1] / n, mPerfAcc[2] / n, mPerfAcc[3] / f, mFrameW, mFrameH);
        mPerfText = b;
        printf("PERF %s\n", b); fflush(stdout);
        mPerfT0 = now; mPerfN = mPerfFrames = 0;
        for (double &a : mPerfAcc) a = 0;
    }
    if (mPerfText.empty() || !mFontBody.ok) return;
    const int S = mScale;
    int w = textWidth(mFontBody, 2, mPerfText, 7 * S);
    roundRect(2, 2, 6 + (float)w / S + 4, 14, 3, 0x101010, 0.8f);
    std::vector<uint32_t> cols(mPerfText.size(), 0xFFB8F0B8u);
    textDraw(mFontBody, 2, mPerfText, cols, (int)((8 + 6) * S), (int)((15 + 11) * S), 7 * S);
}


void cHDRenderer::toastDraw() {
    const int S = mScale;
    float t = (SDL_GetTicks() - mToastT0) / 1000.0f;
    float hold = mToastMs / 1000.0f - 0.5f;
    float a = t < hold ? 1.0f : std::max(0.0f, 1.0f - (t - hold) / 0.5f);     // fades out
    int px = 9 * S;
    int w = textWidth(mFontBody, 2, mToast, px);
    // roundRect works in the units of the menu (engine px from the visible top left corner)
    float x1 = 340.0f, x0 = x1 - (float)w / S - 10.0f, y0 = 4.0f, y1 = 17.0f;
    roundRect(x0, y0, x1, y1, 4.0f, 0x201C24, 0.85f * a);
    std::vector<uint32_t> cols(mToast.size(), 0xFFE8DCC0u);
    // the text colour fades with the box (premultiplied towards the box colour)
    for (auto &c : cols) {
        uint32_t r = (uint32_t)(0x20 + (0xE8 - 0x20) * a), g = (uint32_t)(0x1C + (0xDC - 0x1C) * a), b = (uint32_t)(0x24 + (0xC0 - 0x24) * a);
        c = 0xFF000000u | (r << 16) | (g << 8) | b;
    }
    textDraw(mFontBody, 2, mToast, cols, (int)((8 + x0 + 5) * S), (int)((15 + y1 - 4) * S), px);
}

// (0.58.1) Game paused with F1 in a room: a panel that also says how to save, since the
// game can only be saved on the castle map shown between the rooms
static const uint32_t COL_GOLD_P = 0xE2B866, COL_PALE_P = 0xEDE3CC, COL_GREEN_P = 0x8CF08C;
void cHDRenderer::pauseDraw() {
    // darken the room
    for (auto &px : mFrame) {
        uint32_t r = (px >> 16) & 255, g = (px >> 8) & 255, b = px & 255;
        px = (px >> 24) == 255 ? 0xFF000000u | ((r * 2 / 5) << 16) | ((g * 2 / 5) << 8) | (b * 2 / 5) : pxDarken(px, 102);
    }
    float x0 = 93, x1 = 273, y0 = 92, y1 = 172;
    roundRect(x0, y0, x1, y1, 6, 0x4E9A58, 0.55f);
    roundRect(x0 + 0.8f, y0 + 0.8f, x1 - 0.8f, y1 - 0.8f, 5.4f, 0x0C1610, 0.92f);
    label(mFontTitle, 1, "Paused", COL_GOLD_P, 183, y0 + 19, 13, 1);
    label(mFontBody, 2, cHDTouch::get().enabled() ? "MENU  continue" : "F1  continue", COL_GREEN_P, 183, y0 + 36, 8, 1);
    label(mFontBody, 2, "Games are saved on the castle map,", COL_PALE_P, 183, y0 + 58, 7, 1);
    label(mFontBody, 2, "shown each time you go through a door.", COL_PALE_P, 183, y0 + 69, 7, 1);
}

// (0.59.1, user) A key is drawn as it is where it stands out from the wall behind it; where
// it does not, the version with a light (dark wall) or dark (light wall) outline
cHDRenderer::sTexture *cHDRenderer::keyTexture(int pId, sTexture *pTex, int pX, int pY) {
    if (!pTex) return pTex;
    float kr = 0, kg = 0, kb = 0, wr = 0, wg = 0, wb = 0; int n = 0;
    for (int y = 0; y < pTex->h; y += 2)
        for (int x = 0; x < pTex->w; x += 2) {
            uint32_t p = pTex->px[y * pTex->w + x];
            uint32_t a = p >> 24;
            int fx = pX + x, fy = pY + y;
            if (a < 200 || fx < 0 || fy < 0 || fx >= mFrameW || fy >= mFrameH) continue;
            kr += ((p >> 16) & 255) * 255.0f / a; kg += ((p >> 8) & 255) * 255.0f / a; kb += (p & 255) * 255.0f / a;
            uint32_t w = seenAt(fx, fy);
            wr += (w >> 16) & 255; wg += (w >> 8) & 255; wb += w & 255; ++n;
        }
    if (!n) return pTex;
    kr /= n * 255.0f; kg /= n * 255.0f; kb /= n * 255.0f; wr /= n * 255.0f; wg /= n * 255.0f; wb /= n * 255.0f;
    float lk = 0.3f * kr + 0.59f * kg + 0.11f * kb, lw = 0.3f * wr + 0.59f * wg + 0.11f * wb;
    float d = std::sqrt((kr - wr) * (kr - wr) + (kg - wg) * (kg - wg) + (kb - wb) * (kb - wb));
    if (std::fabs(lk - lw) > 0.22f && d > 0.30f)
        return pTex;                                // it stands out: no outline
    std::ostringstream n2; n2 << "gfx_" << pId << (lw < 0.45f ? "_bordo_chiaro" : "_bordo_scuro");
    sTexture *t = textureGet(n2.str(), pTex->w, pTex->h, -1);
    return t ? t : pTex;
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


// ---------------------------------------------------------------------------
// HD screens: options menu, function key bar, credits
// Coordinates in engine pixels of the visible window (366x272, from (8,15) of the surface)
// ---------------------------------------------------------------------------
static const uint32_t COL_GOLD = 0xE2B866, COL_PALE = 0xEDE3CC, COL_DIM = 0x9C93A8, COL_GREEN = 0x8CF08C;

void cHDRenderer::roundRect(float x0, float y0, float x1, float y1, float r, uint32_t rgb, float a) {
    const int S = mScale;
    float fx0 = (8 + x0) * S, fy0 = (15 + y0) * S, fx1 = (8 + x1) * S, fy1 = (15 + y1) * S, R = r * S;
    for (int y = (int)fy0; y < (int)std::ceil(fy1); ++y)
        for (int x = (int)fx0; x < (int)std::ceil(fx1); ++x) {
            float px = x + 0.5f, py = y + 0.5f;
            float dx = std::max(0.0f, std::max(fx0 + R - px, px - (fx1 - R)));
            float dy = std::max(0.0f, std::max(fy0 + R - py, py - (fy1 - R)));
            float d = std::sqrt(dx * dx + dy * dy) - R;          // < 0 inside
            float cov = std::min(1.0f, std::max(0.0f, 0.5f - d));
            float ex = std::min(1.0f, std::max(0.0f, std::min(px - fx0, fx1 - px) + 0.5f));
            float ey = std::min(1.0f, std::max(0.0f, std::min(py - fy0, fy1 - py) + 0.5f));
            cov = std::min(cov, std::min(ex, ey));
            if (cov > 0) blendPixel(x, y, rgb, a * cov);
        }
}

float cHDRenderer::label(sFont &pFont, int pFontNo, const std::string &pEnglish, uint32_t pRgb, float pX, float pBase,
                         float pSize, int pAlign, float pAlpha, bool pShadow) {
    const std::string pText = hdLang::T(pEnglish);      // (0.77.0) in the chosen language
    const int S = mScale;
    int px = std::max(4, (int)(pSize * S));
    int w = textWidth(pFont, pFontNo, pText, px);
    int x = (int)((8 + pX) * S);
    if (pAlign == 1) x -= w / 2;
    else if (pAlign == 2) x -= w;
    int base = (int)((15 + pBase) * S);
    stbtt_fontinfo *fi = (stbtt_fontinfo *)pFont.info.data();
    float sc = stbtt_ScaleForPixelHeight(fi, (float)px);
    const int sh = std::max(1, px / 14);
    for (int pass = pShadow ? 0 : 1; pass < 2; ++pass) {
        float cx = (float)x;
        for (size_t i = 0; i < pText.size(); ++i) {
            int code = (unsigned char)pText[i];
            int adv, lsb;
            stbtt_GetCodepointHMetrics(fi, code, &adv, &lsb);
            const sGlyph *g = glyphGet(pFont, pFontNo, code, px);
            int gx = (int)std::lround(cx) + g->xoff, gy = base + g->yoff;
            for (int y = 0; y < g->h; ++y)
                for (int xx = 0; xx < g->w; ++xx) {
                    uint8_t a = g->a[y * g->w + xx];
                    if (!a) continue;
                    if (pass == 0)
                        blendPixel(gx + xx + sh, gy + y + sh, 0x000000u, a / 255.0f * 0.75f * pAlpha);
                    else
                        blendPixel(gx + xx, gy + y, pRgb, a / 255.0f * pAlpha);
                }
            cx += adv * sc;
            if (i + 1 < pText.size())
                cx += stbtt_GetCodepointKernAdvance(fi, code, (unsigned char)pText[i + 1]) * sc;
        }
    }
    return (float)w / S;
}

// Function keys, drawn as key caps. On the start screens the Tutorial key is lit.
void cHDRenderer::hintBar(int S, int pMode) {
    (void)S;
    if (!mFontBody.ok || !mFontTitle.ok)
        return;
    bool pMenu = pMode == 1;
    struct K { const char *key, *text; bool lit; };
    std::vector<K> keys = { { "F1", "Castles", false }, { "F2", "Options", false },
                            { "F3", "Best times", false }, { "F4", "Tutorial", true }, { "F5", "Credits", false },
                            { "F6", "Sound", false }, { "F10", "Full screen", false } };
    if (pMenu) keys[0] = { "Esc", "Close", false };
    // castle map, shown between the rooms (0.73.1: save and load are only at the top right)
    if (pMode == 2)
        keys = { { "Action", "Continue", true }, { "Esc", "End game", false },
                 { "F6", "Sound", false }, { "F10", "Full screen", false } };
    // (0.78.0) touch screens: no keys to show, the chips themselves are the buttons (no full screen)
    const bool touch = cHDTouch::get().enabled();
    if (touch)
        keys.erase(std::remove_if(keys.begin(), keys.end(), [](const K &k) { return std::string(k.key) == "F10"; }), keys.end());
    if (touch && cHDTouch::get().sideRoom()) {           // (0.78.3, user) buttons at the sides
        for (auto &k : keys)
            mTouchChips.push_back({ k.text, k.key, k.lit });
        return;
    }
    const float ks = 5.6f, ts = 6.8f, gap = touch ? 9.0f : 6.0f, pad = 2.6f;
    std::vector<float> kw, tw;
    float total = 0;
    for (auto &k : keys) {
        kw.push_back(touch ? -3.0f : textWidth(mFontTitle, 1, hdLang::T(k.key), (int)(ks * mScale)) / (float)mScale + 2 * pad);
        tw.push_back(textWidth(mFontBody, 2, hdLang::T(k.text), (int)(ts * mScale)) / (float)mScale);
        total += kw.back() + 3 + tw.back() + gap;
    }
    total -= gap;
    float y0 = 245.5f, y1 = 255.5f;      // the window shows the surface down to about y 258
    if (!pMenu)
        roundRect(4, y0 - 2, 362, y1 + 2, 3, 0x07060C, 0.72f);
    float x = 183 - total / 2;
    mHintTicks = SDL_GetTicks();
    for (size_t i = 0; i < keys.size(); ++i) {
        bool lit = keys[i].lit;
        mHintRects.push_back({ x - 3, y0 - 4, x + kw[i] + 3 + tw[i] + 3, y1 + 4, keys[i].key });
        if (touch) {
            roundRect(x - 3, y0 - 1.5f, x + tw[i] + 3, y1 + 0.5f, 4, lit ? 0x9CF09C : COL_GOLD, 0.9f);
            roundRect(x - 2.4f, y0 - 0.9f, x + tw[i] + 2.4f, y1 - 0.1f, 3.6f, lit ? 0x1E4A26 : 0x2A2433, 1.0f);
            label(mFontBody, 2, keys[i].text, lit ? 0xFFFFFF : COL_PALE, x, y1 - 3.0f, ts, 0);
            x += tw[i] + gap;
            continue;
        }
        if (lit) roundRect(x - 2, y0 - 1.5f, x + kw[i] + 3 + tw[i] + 2, y1 + 0.5f, 4, 0x2E7A3A, 0.55f);
        roundRect(x, y0, x + kw[i], y1 - 1, 2.2f, lit ? 0x9CF09C : 0xBFB39A, 1.0f);
        roundRect(x + 0.6f, y0 + 0.6f, x + kw[i] - 0.6f, y1 - 1.8f, 1.8f, lit ? 0x1E4A26 : 0x2A2433, 1.0f);
        label(mFontTitle, 1, keys[i].key, lit ? COL_GREEN : COL_GOLD, x + kw[i] / 2, y1 - 3.4f, ks, 1, 1.0f, false);
        label(mFontBody, 2, keys[i].text, lit ? 0xFFFFFF : COL_PALE, x + kw[i] + 3, y1 - 3.0f, ts, 0);
        x += kw[i] + 3 + tw[i] + gap;
    }
}

// (0.78.3) Touch: rooms are shown without the black margins (the menus, map and screens whole)
bool cHDRenderer::touchCrop() const {
    return (mRoomMode || mIntroTitle) && !mTitleMode && !mMapMode && !mEscapeMode && !mScoresMode && !mMenuOn
        && !mCredits && !mDialogOn && !mBivioOn;
}

// (0.78.0) Touch: the key of the hint bar chip at window position (pNx, pNy), 0..1, "" if none
std::string cHDRenderer::hintHit(float pNx, float pNy) const {
    // window position (0..1) -> frame -> label units (labels draw at (8 + x, 15 + y) * scale)
    const float pX = mLastSrc[0] + pNx * mLastSrc[2] - 8, pY = mLastSrc[1] + pNy * mLastSrc[3] - 15;
    for (const sHintRect &r : mHintRects)
        if (pX >= r.x0 && pX <= r.x1 && pY >= r.y0 && pY <= r.y1)
            return r.key;
    return std::string();
}

void cHDRenderer::menuDraw(int S) {
    // background: the title picture, dark, under a violet veil
    if (sTexture *t = textureGet("menu_sfondo", 366 * S, 272 * S, -1))
        blit(t, 8 * S, 15 * S);
    else if (sTexture *t2 = textureGet("mappa_sfondo", 366 * S, 272 * S, -1))
        blit(t2, 8 * S, 15 * S);

    label(mFontTitle, 1, "Options", COL_GOLD, 183, 27, 19, 1);
    const bool anyCastle = std::any_of(mMenuItems.begin(), mMenuItems.end(), [](const sMenuEntry &e) { return e.action == 2; });
    label(mFontBody, 2, anyCastle ? "Up/Down: move    Left/Right: other column    Action: select    Esc: close"
                                  : "Up/Down: move    Action: select    Esc: close", COL_DIM, 183, 38, 6.8f, 1);

    auto isTutorial = [](const std::string &n) {
        std::string l; for (char c : n) l += (char)tolower((unsigned char)c);
        return l == "tutorial"; };

    // Left: the game options and how to start a game; right: all the castles in one column
    // (Up/Down go through the whole list, Left/Right jump between the two columns)
    // --- game options ---
    roundRect(13, 44, 179, 124, 5, COL_GOLD, 0.30f);
    roundRect(13.6f, 44.6f, 178.4f, 123.4f, 4.6f, 0x0C0A16, 0.80f);
    label(mFontTitle, 1, "Game", COL_GOLD, 24, 57, 9, 0);
    int row = 0;
    std::vector<int> castles;
    for (size_t i = 0; i < mMenuItems.size(); ++i) {
        const sMenuEntry &e = mMenuItems[i];
        if (e.action == 2) { castles.push_back((int)i); continue; }
        float y = 73 + row * 14.0f;
        bool sel = (int)i == mMenuSel;
        if (sel) {
            roundRect(19, y - 10.5f, 173, y + 4, 3, COL_GOLD, 0.28f);
            roundRect(19, y - 10.5f, 21.2f, y + 4, 1, COL_GOLD, 0.95f);
        }
        const char *txt = e.action == 3 ? "Load saved game" : e.action == 4 ? "Best times" :
                          e.action == 0 ? "Unlimited lives" : e.action == 1 ? "Close menu" : e.text.c_str();
        label(mFontBody, 2, txt, sel ? 0xFFFFFF : COL_PALE, 27, y, 9.5f, 0);
        if (e.action == 0) {                    // ON / OFF switch
            roundRect(132, y - 9, 168, y + 2.5f, 5.5f, mMenuUnlimited ? 0x2F8A3C : 0x3A3442, 1.0f);
            float kx = mMenuUnlimited ? 157 : 143;
            roundRect(kx - 10, y - 8, kx + 10, y + 1.5f, 4.7f, mMenuUnlimited ? 0x9CF09C : 0x8A8296, 1.0f);
            label(mFontTitle, 1, mMenuUnlimited ? "ON" : "OFF", mMenuUnlimited ? 0x123A18 : 0x24202C, kx, y - 0.8f, 6.5f, 1, 1.0f, false);
        }
        ++row;
    }

    // --- (0.72.0) HD settings: virtual rows under the game options (see cCreep::optionsMenu) ---
    const sHDSettings &cfg = sHDSettings::get();
    roundRect(13, 128, 179, 195, 5, 0x6A7FB0, 0.40f);
    roundRect(13.6f, 128.6f, 178.4f, 194.4f, 4.6f, 0x0A0C18, 0.85f);
    label(mFontTitle, 1, "Settings", COL_GOLD, 24, 140, 8.5f, 0);
    struct SR { const char *text; bool on, usable; };
    const bool it = cfg.lang == hdLang::IT;
    const SR sets[5] = {
        { "GPU rendering", cfg.gpuOn(), cfg.gpuAvailable },
        { "Safe room entry", cfg.safeEntry, true },
        { "Easy mode", cfg.easy, true },
        { "Map key hints", cfg.mapHints, true },
        { "Language", it, true },                       // (0.77.0) English / Italian
    };
    for (int i = 0; i < 5; ++i) {
        float y = 150 + i * 10.0f;
        bool sel = i == mMenuSetting;
        if (sel) {
            roundRect(19, y - 8.0f, 173, y + 2.5f, 3, COL_GOLD, 0.28f);
            roundRect(19, y - 8.0f, 21.2f, y + 2.5f, 1, COL_GOLD, 0.95f);
        }
        const SR &r = sets[i];
        label(mFontBody, 2, r.text, !r.usable ? COL_DIM : sel ? 0xFFFFFF : COL_PALE, 27, y, 8.2f, 0);
        const bool on = r.on && r.usable;
        const bool lang = i == 4;                       // a language, not a switch: both look "on"
        const uint32_t track = !r.usable ? 0x26222C : (on || lang) ? 0x2F8A3C : 0x3A3442;
        const uint32_t knob = !r.usable ? 0x4A4452 : (on || lang) ? 0x9CF09C : 0x8A8296;
        roundRect(136, y - 7.0f, 166, y + 1.5f, 4.3f, track, 1.0f);
        float kx = on ? 157 : 145;
        roundRect(kx - 8.5f, y - 6.3f, kx + 8.5f, y + 0.8f, 3.5f, knob, 1.0f);
        const char *badge = lang ? (it ? "IT" : "EN") : !r.usable ? "N/A" : on ? "ON" : "OFF";
        label(mFontTitle, 1, badge, !r.usable ? 0x9A93A6 : (on || lang) ? 0x123A18 : 0x24202C,
              kx, y - 1.2f, 5.4f, 1, 1.0f, false);
    }

    // --- how to start (and save) a game ---
    roundRect(13, 198, 179, 237, 5, 0x4E9A58, 0.45f);
    roundRect(13.7f, 198.7f, 178.3f, 236.3f, 4.5f, 0x0C1610, 0.88f);
    label(mFontTitle, 1, "How to play", COL_GOLD, 24, 208, 8.5f, 0);
    struct HL { const char *head, *text; };
    static const HL how[] = {
        { "Castles",     "F1 on the title: the crossroads" },
        { "Tutorial",    "F4 on the title screens" },
        { "Save, load",  "F1 / F2 on the map between rooms" },
    };
    static const HL howTouch[] = {           // (0.78.0) touch screen
        { "Castles",     "MENU on the title: the crossroads" },
        { "Tutorial",    "its button on the title screens" },
        { "Save, load",  "on the map between rooms" },
    };
    const HL *hw = cHDTouch::get().enabled() ? howTouch : how;
    for (int i = 0; i < 3; ++i) {
        float y = 217.5f + i * 8.2f;
        label(mFontBody, 2, hw[i].head, COL_GREEN, 24, y, 6.6f, 0);
        label(mFontBody, 2, hw[i].text, COL_PALE, hdLang::italian() ? 70 : 62, y, 6.0f, 0);
    }

    // --- (0.75.0, user) options on F2: the controls in the right column (castles are on F1) ---
    if (castles.empty()) {
        roundRect(187, 44, 353, 236, 5, COL_GOLD, 0.30f);
        roundRect(187.6f, 44.6f, 352.4f, 235.4f, 4.6f, 0x0C0A16, 0.80f);
        label(mFontTitle, 1, "Controls", COL_GOLD, 198, 57, 9, 0);
        // (0.75.1, user) the game keys drawn as simple keycaps: quicker to read than sentences.
        // A line: "#K" is a keycap with text K, "<" ">" "^" "v" arrow keycaps, anything else a word.
        auto keycap = [&](float x, float base, const std::string &k) -> float {
            const float ks = 5.0f, top = base - 7.6f, bot = base + 1.8f;
            bool arrow = k.size() == 1 && strchr("<>^v", k[0]);
            float w = arrow ? 8.6f : textWidth(mFontTitle, 1, hdLang::T(k), (int)(ks * S)) / (float)S + 5.0f;
            roundRect(x, top, x + w, bot, 1.8f, 0xBFB39A, 1.0f);
            roundRect(x + 0.6f, top + 0.6f, x + w - 0.6f, bot - 0.9f, 1.5f, 0x2A2433, 1.0f);
            if (arrow) {                        // a small filled triangle
                float cx = (8 + x + w / 2) * S, cy = (15 + (top + bot - 0.3f) / 2) * S, r = 2.3f * S;
                for (int yy = (int)(cy - r); yy <= (int)(cy + r); ++yy)
                    for (int xx = (int)(cx - r); xx <= (int)(cx + r); ++xx) {
                        if (xx < 0 || yy < 0 || xx >= mFrameW || yy >= mFrameH) continue;
                        float u = (xx + 0.5f - cx) / r, v = (yy + 0.5f - cy) / r;
                        if (k[0] == '<') { float q = u; u = -v; v = q; }        // rotate the "^" shape
                        else if (k[0] == '>') { float q = u; u = v; v = -q; }
                        else if (k[0] == 'v') v = -v;
                        bool in = v <= 0.75f && v >= -0.85f && std::fabs(u) <= (v + 0.85f) * 0.62f;
                        if (in) { uint32_t &dp = mFrame[(size_t)yy * mFrameW + xx]; dp = pxOverF(dp, 0xE2B866, 1.0f); }
                    }
            } else
                label(mFontTitle, 1, k, 0xE2B866, x + w / 2, base - 0.6f, ks, 1, 1.0f, false);
            return w;
        };
        if (cHDTouch::get().enabled()) {      // (0.78.0) touch screen: the on-screen buttons
            struct TL { const char *head, *text; };
            static const TL tl[] = {
                { "Pad",        "move, climb, choose" },
                { "Pad up",     "go through an open door" },
                { "ACTION",     "action / fire, select" },
                { "MENU",       "castles, pause, save on the map" },
                { "BACK",       "close, restart the room" },
                { "Side buttons", "what the screen offers" },
                { "Gamepad",    "also works (Bluetooth / USB)" },
            };
            float ty = 75;
            for (const TL &t : tl) {
                label(mFontBody, 2, t.head, COL_GREEN, 198, ty, 6.6f, 0);
                label(mFontBody, 2, t.text, COL_PALE, hdLang::italian() ? 258 : 250, ty, 6.0f, 0);
                ty += 21;
            }
            hintBar(S, 1);
            label(mFontBody, 2, "HD " DRCREEP_HD_VERSION, COL_DIM, 350, 242, 5.5f, 2, 0.8f);
            return;
        }
        struct CL { const char *head; std::vector<std::string> items; };
        static const CL ctl[] = {
            { "Player 1", { "#W", "#A", "#S", "#D", "move", "#Space", "action", "#E", "door" } },
            { "Player 2", { "<", "^", "v", ">", "move", "#R Ctrl", "action", "#R Shift", "door" } },
            { "Gamepad",  { "#Stick", "move", "#Cross", "action", "#Circle", "door" } },
            { "Title",    { "#F1", "castles", "#F2", "options", "#F3", "times", "#F4", "tutorial" } },
            { "In game",  { "#F1", "pause", "#Esc", "restart", "#F6", "sound", "#F10", "screen" } },
            { "Map",      { "#F1", "save", "#F2", "load", "#Start", "save", "#Square", "load" } },
        };
        float y = 70;
        for (const CL &c : ctl) {
            label(mFontBody, 2, c.head, COL_GREEN, 196, y, 6.4f, 0);
            float x = 198, base = y + 11.5f;
            for (size_t i = 0; i < c.items.size(); ++i) {
                const std::string &it = c.items[i];
                bool key = it[0] == '#' || (it.size() == 1 && strchr("<>^v", it[0]));
                if (key) {
                    x += keycap(x, base, it[0] == '#' ? it.substr(1) : it);
                    bool nextKey = i + 1 < c.items.size() && (c.items[i + 1][0] == '#' || c.items[i + 1].size() == 1);
                    x += nextKey ? 1.2f : 2.2f;
                } else {
                    x += label(mFontBody, 2, it, COL_PALE, x, base, 5.6f, 0) + 5.0f;
                }
            }
            y += 26.5f;
        }
        label(mFontBody, 2, "F2 again: the full control screens", COL_DIM, 270, 232, 5.6f, 1);
        hintBar(S, 1);
        label(mFontBody, 2, "HD " DRCREEP_HD_VERSION, COL_DIM, 350, 242, 5.5f, 2, 0.8f);
        return;
    }

    // --- castles, one column ---
    roundRect(187, 44, 353, 236, 5, COL_GOLD, 0.30f);
    roundRect(187.6f, 44.6f, 352.4f, 235.4f, 4.6f, 0x0C0A16, 0.80f);
    label(mFontTitle, 1, "Castles", COL_GOLD, 198, 57, 9, 0);
    if (mMenuLoaded >= 0 && mMenuLoaded < (int)mMenuItems.size()) {
        std::string ln = mMenuItems[mMenuLoaded].text;
        for (size_t k = 0; k < ln.size(); ++k) ln[k] = (char)(k == 0 ? toupper((unsigned char)ln[k]) : tolower((unsigned char)ln[k]));
        label(mFontBody, 2, hdLang::T("Loaded: ") + ln, COL_DIM, 343, 57, 7, 2);
    }
    float rh = castles.empty() ? 10.0f : std::min(12.0f, 164.0f / (float)castles.size());
    float fs = std::min(8.5f, rh * 0.82f);
    for (size_t n = 0; n < castles.size(); ++n) {
        int i = castles[n];
        float y = 72 + n * rh;
        bool sel = i == mMenuSel, loaded = i == mMenuLoaded, tut = isTutorial(mMenuItems[i].text);
        if (sel) {
            roundRect(193, y - rh * 0.78f, 347, y + rh * 0.3f, 2.5f, tut ? COL_GREEN : COL_GOLD, 0.28f);
            roundRect(193, y - rh * 0.78f, 195.2f, y + rh * 0.3f, 1, tut ? COL_GREEN : COL_GOLD, 0.95f);
        }
        if (loaded) roundRect(199.5f, y - rh * 0.42f, 202.5f, y - rh * 0.42f + 3, 1.5f, COL_GOLD, 1.0f);
        std::string nm = mMenuItems[i].text;
        for (size_t k = 0; k < nm.size(); ++k)
            nm[k] = (char)(k == 0 ? toupper((unsigned char)nm[k]) : tolower((unsigned char)nm[k]));
        label(mFontBody, 2, nm, sel ? 0xFFFFFF : tut ? COL_GREEN : loaded ? COL_GOLD : COL_PALE, 206, y, fs, 0);
        if (tut) label(mFontBody, 2, "14 rooms, one per object", COL_DIM, 343, y, fs * 0.8f, 2);
    }

    hintBar(S, 1);
    label(mFontBody, 2, "HD " DRCREEP_HD_VERSION, COL_DIM, 350, 242, 5.5f, 2, 0.8f);
}

void cHDRenderer::creditsDraw(int S) {
    if (sTexture *t = textureGet("crediti_sfondo", 366 * S, 272 * S, -1))
        blit(t, 8 * S, 15 * S);
    if (!mFontBody.ok || !mFontTitle.ok)
        return;
    // kind: 0 big title, 1 subtitle, 2 role, 3 name, 4 note, 5 space, 6 photo (texture name),
    // 7 large name, 8 (0.71.1, user) the game's logo as on the title screen (titolo_logo.png:
    // UnifrakturMaguntia and Creepster; without it the two lines in the title font)
    struct L { int kind; const char *text; };
    static const L lines[] = {
        { 8, "titolo_logo" }, { 1, "HD Edition  -  version " DRCREEP_HD_VERSION }, { 5, "" }, { 5, "" },
        // dedication to the author of the original game (0.64.0: no photo, user)
        { 5, "" }, { 1, "In Loving Memory Of" }, { 7, "Ed Hobbs" },
        { 4, "creator of The Castles of Doctor Creep" },
        { 4, "This remake is dedicated to him." }, { 5, "" }, { 5, "" }, { 5, "" },
        { 2, "Original game" }, { 3, "Ed Hobbs" }, { 4, "Commodore 64, 1984  -  published by Broderbund Software" }, { 5, "" },
        { 2, "Open source C++ reimplementation" }, { 3, "Robert Crossfield (segrax)" },
        { 4, "reverse engineered from the original 6502 code  -  GNU GPL v3" },
        { 4, "castle builder and the castle maps used for this remake" }, { 5, "" },
        { 2, "HD remake" }, { 3, "Claude (Anthropic)" },
        { 4, "HD renderer, depth layers and objects with state" },
        { 4, "procedural props, map, menus, texts and credits" },
        { 4, "audio integration and Windows build" }, { 5, "" },
        { 2, "Project, art direction and testing" }, { 3, "Alessandro Olivieri  aka  Eclet74" }, { 5, "" },
        { 2, "HD artwork" }, { 3, "AI images generated with Magnific and SpriteCook" },
        { 4, "rooms, characters and objects, redrawn and fitted to the original shapes" }, { 5, "" },
        { 2, "Music" }, { 3, "Kevin MacLeod  (incompetech.com)" },
        { 4, "Graveyard Shift  -  Halls of the Undead" }, { 4, "Phantom from Space  -  Supernatural Radio A" },
        { 4, "Creative Commons: By Attribution 4.0" }, { 5, "" },
        { 2, "Sound effects" }, { 3, "Zane Little Music  -  Kenney  -  artisticdude  -  psychhead_" },
        { 3, "rubberduck" },
        { 4, "CC0, from OpenGameArt.org" },
        { 3, "SoundDino.com" }, { 4, "gate creak  -  opening music  -  victory tune" }, { 4, "death cry  -  door button  -  lock  -  electric hum" }, { 4, "gears  -  dripping water  -  ghostly moan  -  fans" }, { 4, "monster cries  -  mummy awakening  -  bubbling flasks  -  steam" }, { 4, "forge fire  -  anvil  -  wind  -  chains" }, { 5, "" },
        { 2, "Fonts" }, { 3, "Cinzel  -  Natanael Gama" }, { 3, "Josefin Sans  -  Santiago Orozco" },
        { 3, "Creepster  -  Font Diner" }, { 3, "UnifrakturMaguntia  -  j. 'mach' wust" },
        { 4, "Google Fonts, SIL Open Font License" }, { 5, "" },
        { 2, "Built with" }, { 3, "SDL2  -  reSID by Dag Lem" }, { 3, "stb_image and stb_truetype by Sean Barrett" }, { 5, "" }, { 5, "" },
        { 2, "Disclaimer" },
        { 4, "This is an amateur, non-commercial fan project." },
        { 4, "It is not meant to be distributed or sold." },
        { 4, "It was made as a tribute to the original game by Ed Hobbs" },
        { 4, "and as a study of what Claude Code can do." },
        { 4, "The original game remains the property of its rights holders:" },
        { 4, "an original copy of the game disk is needed to play." }, { 5, "" }, { 5, "" },
        { 1, "Thank you for playing" }, { 4, "Escape the castles, if you can..." },
    };
    const float speed = 15.0f;                      // engine pixels per second
    float t = (SDL_GetTicks() - mCreditsStart) / 1000.0f;
    float y = 258 - t * speed;
    for (const L &l : lines) {
        const int photoW = 60, photo = 80;          // photo size (engine pixels, portrait)
        sTexture *ph = l.kind == 6 ? textureGet(l.text, photoW * S, photo * S, -1) : nullptr;
        if (l.kind == 6 && !ph) continue;
        sTexture *lg = l.kind == 8 ? textureGet(l.text, 240 * S, 76 * S, -1) : nullptr;
        if (l.kind == 8 && !lg) {           // no logo image: the two lines in the title font
            for (const char *tx : { "The Castles of", "Doctor Creep" }) {
                float b = y + 26 * 0.75f; y += 26;
                float aa = std::min(1.0f, std::max(0.0f, (b - 16) / 40.0f)) * std::min(1.0f, std::max(0.0f, (246 - b) / 40.0f));
                if (aa > 0) label(mFontTitle, 1, tx, COL_GOLD, 183, b, 24, 1, aa);
            }
            continue;
        }
        float h = l.kind == 6 ? photo - 8 :    // (0.60.1) its bottom fades out
                  l.kind == 8 ? 58 :          // the logo's text: rows 9-66 of the image
                  l.kind == 7 ? 20 : l.kind == 0 ? 26 : l.kind == 1 ? 15 : l.kind == 2 ? 14 : l.kind == 3 ? 13 : l.kind == 4 ? 10 : 9;
        if (l.kind == 2) y += 4;
        float base = y + h * 0.75f;
        y += h;
        if (base < -10 - (l.kind >= 6 && l.kind != 7 ? h : 0) || base > 300 + (l.kind >= 6 && l.kind != 7 ? h : 0) || l.kind == 5) continue;
        float a = std::min(1.0f, std::max(0.0f, (base - 16) / 40.0f)) * std::min(1.0f, std::max(0.0f, (246 - base) / 40.0f));
        if (a <= 0) continue;
        if (l.kind == 8) {
            // the logo, faded in and out with the text like the photo
            uint32_t v = (uint32_t)(a * 255);
            blitBlend(lg, (183 - 120) * S, (int)((y - h - 9) * S), BLEND_NORMAL, (v << 16) | (v << 8) | v);
            continue;
        }
        if (l.kind == 6) {
            // photo, faded in and out with the text (multiplied towards the dark background)
            uint32_t v = (uint32_t)(a * 255);
            float top = y - h + 2;
            blitBlend(ph, (int)((183 - photoW / 2.0f) * S), (int)(top * S), BLEND_NORMAL, (v << 16) | (v << 8) | v);
            continue;
        }
        switch (l.kind) {
        case 7: label(mFontTitle, 1, l.text, 0xFFFFFF, 183, base, 16, 1, a); break;
        case 0: label(mFontTitle, 1, l.text, COL_GOLD, 183, base, 24, 1, a); break;
        case 1: label(mFontBody, 2, l.text, COL_PALE, 183, base, 10, 1, a); break;
        case 2: label(mFontTitle, 1, l.text, COL_GOLD, 183, base, 8.5f, 1, a); break;
        case 3: label(mFontBody, 2, l.text, 0xFFFFFF, 183, base, 11, 1, a); break;
        default: label(mFontBody, 2, l.text, COL_DIM, 183, base, 7.5f, 1, a); break;
        }
    }
    if (y < -10)
        mCreditsDone = true;
    label(mFontBody, 2, "Esc or action: back", COL_DIM, 350, 253, 6, 2, 0.7f);
}

// (0.73.0) Save and load dialogs, over the options menu background (visible-screen coordinates)
void cHDRenderer::dialogDraw(int S) {
    if (sTexture *t = textureGet("menu_sfondo", 366 * S, 272 * S, -1))
        blit(t, 8 * S, 15 * S);
    else if (sTexture *t2 = textureGet("mappa_sfondo", 366 * S, 272 * S, -1))
        blit(t2, 8 * S, 15 * S);

    label(mFontTitle, 1, mDialogTitle, COL_GOLD, 183, 40, 19, 1);
    label(mFontBody, 2, mDialogHelp, COL_DIM, 183, 238, 6.8f, 1);

    if (!mDialogList) {
        roundRect(33, 96, 333, 140, 5, COL_GOLD, 0.30f);
        roundRect(33.6f, 96.6f, 332.4f, 139.4f, 4.6f, 0x0C0A16, 0.85f);
        label(mFontBody, 2, "Name of the saved game", COL_DIM, 45, 110, 6.8f, 0);
        float w = label(mFontBody, 2, mDialogText, COL_PALE, 45, 129, 10, 0);
        if ((SDL_GetTicks() / 450) % 2 == 0)
            roundRect(46 + w, 120, 47.2f + w, 131, 0.4f, COL_GOLD, 0.95f);
        return;
    }

    roundRect(23, 52, 343, 228, 5, COL_GOLD, 0.30f);
    roundRect(23.6f, 52.6f, 342.4f, 227.4f, 4.6f, 0x0C0A16, 0.85f);
    if (mDialogItems.empty()) {
        label(mFontBody, 2, "No saved games yet", COL_PALE, 183, 140, 9, 1);
        return;
    }
    const int rows = 10;
    const int n = (int)mDialogItems.size();
    int first = std::max(0, std::min(mDialogSel - rows / 2, n - rows));
    for (int r = 0; r < rows && first + r < n; ++r) {
        const int i = first + r;
        const float y = 70 + r * 16.0f;
        const bool sel = i == mDialogSel;
        if (sel) {
            roundRect(29, y - 11, 337, y + 4, 3, COL_GOLD, 0.28f);
            roundRect(29, y - 11, 31.2f, y + 4, 1, COL_GOLD, 0.95f);
        }
        std::string name = mDialogItems[i].name;
        while (name.size() > 4 && textWidth(mFontBody, 2, name, (int)(8 * S)) / (float)S > 180)
            name = name.substr(0, name.size() - 4) + "...";
        label(mFontBody, 2, name, sel ? 0xFFFFFF : COL_PALE, 36, y, 8, 0);
        label(mFontBody, 2, mDialogItems[i].detail, sel ? COL_GOLD : COL_DIM, 331, y, 6.8f, 2);
    }
    if (first > 0)
        label(mFontBody, 2, "more above", COL_DIM, 183, 58.5f, 5.5f, 1);
    if (first + rows < n)
        label(mFontBody, 2, "more below", COL_DIM, 183, 225, 5.5f, 1);
}

// ---------------------------------------------------------------------------
// (0.75.0, user) Castle selection: a grotesque signpost at a crossroads at night. Every castle
// has a board with its name carved through; the chosen one is lit from behind. On confirm the
// player, seen from behind, walks up the road (up and to the right) into the black forest,
// growing smaller and darker until it is gone.
// ---------------------------------------------------------------------------
static std::string lowerStr(std::string s) {
    for (auto &c : s) c = (char)tolower((unsigned char)c);
    return s;
}

void cHDRenderer::bivioLoad() {
    mBoards.clear();
    std::ifstream f(mPath + "bivio.txt");
    std::string line;
    while (std::getline(f, line)) {
        std::istringstream ss(line);
        std::string key;
        if (!(ss >> key) || key[0] == '#') continue;
        if (key == "cartello") {
            sBoard b;
            if (ss >> b.key >> b.x >> b.y >> b.w >> b.h) mBoards.push_back(b);
        } else if (key == "strada") {
            for (float &v : mRoad) ss >> v;
        }
    }
}

void cHDRenderer::bivioSet(bool pOn, const std::string &pSel, const std::string &pLoaded, float pWalk) {
    mBivioOn = pOn;
    mBivioSel = lowerStr(pSel);
    mBivioLoaded = lowerStr(pLoaded);
    mBivioWalk = pWalk;
}

// a texture drawn at scale pK (bilinear), with an alpha and a brightness factor
void cHDRenderer::blitScaled(const sTexture *pTex, float pX, float pY, float pK, float pAlpha, float pBright) {
    if (!pTex || pK <= 0 || pAlpha <= 0.01f) return;
    float dw = pTex->w * pK, dh = pTex->h * pK;
    int ix0 = (int)floorf(pX), iy0 = (int)floorf(pY), ix1 = (int)ceilf(pX + dw), iy1 = (int)ceilf(pY + dh);
    for (int dy = std::max(0, iy0); dy < std::min(mFrameH, iy1); ++dy) {
        float sy = (dy + 0.5f - pY) / pK - 0.5f;
        int ty = (int)floorf(sy); float fy = sy - ty;
        for (int dx = std::max(0, ix0); dx < std::min(mFrameW, ix1); ++dx) {
            float sx = (dx + 0.5f - pX) / pK - 0.5f;
            int tx = (int)floorf(sx); float fx = sx - tx;
            float acc[4] = { 0, 0, 0, 0 };
            for (int j = 0; j < 4; ++j) {
                int px = tx + (j & 1), py = ty + (j >> 1);
                if (px < 0 || py < 0 || px >= pTex->w || py >= pTex->h) continue;
                float wgt = ((j & 1) ? fx : 1 - fx) * ((j >> 1) ? fy : 1 - fy);
                uint32_t c = pTex->px[(size_t)py * pTex->w + px];
                acc[0] += wgt * (c >> 24); acc[1] += wgt * ((c >> 16) & 255);
                acc[2] += wgt * ((c >> 8) & 255); acc[3] += wgt * (c & 255);
            }
            float a = acc[0] * pAlpha;
            if (a < 1.0f) continue;
            float ia = 1.0f - a / 255.0f;
            uint32_t &dp = mFrame[(size_t)dy * mFrameW + dx];
            uint32_t R = (uint32_t)std::min(255.0f, acc[1] * pAlpha * pBright + ((dp >> 16) & 255) * ia);
            uint32_t G = (uint32_t)std::min(255.0f, acc[2] * pAlpha * pBright + ((dp >> 8) & 255) * ia);
            uint32_t B = (uint32_t)std::min(255.0f, acc[3] * pAlpha * pBright + (dp & 255) * ia);
            dp = pxPack((uint32_t)(a + (dp >> 24) * ia + 0.5f), R, G, B);
        }
    }
}

void cHDRenderer::bivioDraw(int S) {
    const int X0 = 8 * S, Y0 = 15 * S;      // the pictures cover the whole window (366 x 272 from 8,15)
    if (sTexture *bg = textureGet("bivio_sfondo", 366 * S, 272 * S, -1))
        blit(bg, X0, Y0);
    // boards: the chosen one last, lit, so nothing covers it
    const sBoard *sel = nullptr;
    for (const sBoard &b : mBoards) {
        if (b.key == mBivioSel) { sel = &b; continue; }
        if (sTexture *t = textureGet("bivio_" + b.key, (int)lroundf(b.w * S), (int)lroundf(b.h * S), -1))
            blit(t, X0 + (int)lroundf(b.x * S), Y0 + (int)lroundf(b.y * S));
    }
    if (sel) {
        float pulse = 0.85f + 0.15f * sinf(SDL_GetTicks() / 260.0f);
        sTexture *t = textureGet("bivio_" + sel->key + "_luce", (int)lroundf(sel->w * S), (int)lroundf(sel->h * S), -1);
        if (t) blitScaled(t, X0 + sel->x * S, Y0 + sel->y * S, 1.0f, 1.0f, mBivioWalk >= 0 ? 1.0f : pulse);
    }

    // (0.75.1, user) no player figure: out of scale with the scene. The title stands at the
    // dark opening of the forest on the right (user), clear of the castle, with the chosen castle in gothic letters
    sFont &goth = mFontGothic.ok ? mFontGothic : mFontTitle;
    const int gothNo = mFontGothic.ok ? 3 : 1;
    label(mFontTitle, 1, "Choose your castle", COL_GOLD, 249, 124, 9.5f, 1);
    if (sel) {
        std::string nm = sel->key;
        if (!nm.empty()) nm[0] = (char)toupper((unsigned char)nm[0]);
        bool tut = sel->key == "tutorial";
        label(goth, gothNo, nm, tut ? 0xFF6A50 : 0xF2D08A, 249, 145, 17, 1);
        if (tut)
            label(mFontBody, 2, "14 rooms, one per object", 0xE8B0A0, 249, 157, 6.4f, 1);
        else if (sel->key == mBivioLoaded)
            label(mFontBody, 2, "current castle", COL_DIM, 249, 157, 6.4f, 1);
    }
    label(mFontBody, 2, "Up/Down: choose   Action: go   Esc: back", COL_DIM, 300, 250, 6.2f, 1);
}

// (0.75.0, user) intro title: the active castle under the scene, in evidence; (0.75.1, user)
// no plaque, only a discreet "F1 to choose" (0.75.2: above it) (the key is also in the hint bar)
void cHDRenderer::introPlaqueDraw(int S) {
    (void)S;
    const std::string &name = mIntroLines[0];
    label(mFontBody, 2, cHDTouch::get().enabled() ? "Tap MENU to choose" : "F1 to choose", 0x9C8F78, 176, 170, 6.4f, 1, 0.85f);     // (0.75.2, user) above the name
    label(mFontTitle, 1, name, 0xF2C66A, 176, 187, 17, 1);
}
