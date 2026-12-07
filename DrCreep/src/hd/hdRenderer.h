/*
 *  The Castles of Dr. Creep - HD renderer
 *  ---------------------------------------
 *  Optional high-resolution layer: every image the engine draws (by graphic ID)
 *  can be replaced by a PNG texture from data/hd/. The original C64 rendering
 *  keeps running underneath, so game logic, collisions and sprite priorities are
 *  unchanged; anything without an HD texture falls back to the original pixels.
 *
 *  data/hd/ contents (all optional):
 *     gfx_NNN.png   replacement for room graphic NNN (drawn by screenDraw)
 *     spr_NNN.png   replacement for sprite image NNN
 *     backdrop.png  background painted behind every room
 *     title.png     title screen
 *     gfx_NNN_luce.png  overlay drawn over gfx NNN, tinted with the live cell colour ("luce" in hd.txt)
 *     hd.txt        options and dynamic tints (see hd/LEGGIMI-HD.txt)
 */

#ifndef HD_RENDERER_H
#define HD_RENDERER_H

#include <SDL.h>
#include <string>
#include <vector>
#include <map>
#include <stdint.h>

class cScreenSurface;
class cSprite;
struct sBackgroundColor;

class cHDRenderer {
public:
    struct sTexture {
        int w = 0, h = 0;
        std::vector<uint32_t> px;   // premultiplied ARGB
    };

private:
    struct sStamp {
        int id;
        int cellX, py;              // C64 bitmap cell column, pixel row (can be negative)
        int w, h;                   // bytes / rows
        std::vector<uint8_t> bits;  // pixel data at draw time (for validation)
        uint8_t screenColor, colorRam;
    };
    struct sTintRule { int slot; };     // 1,2,3 = bit pair of the C64 colour data, 0 = sprite colour
    struct sLightRule { int slot, dx, dy; };  // overlay tinted with the LIVE colour of cell (+dx, +dy)

    bool                      mEnabled = false;
    int                       mScale = 4;
    std::string               mPath;
    SDL_Texture              *mTexture = nullptr;
    std::vector<uint32_t>     mFrame;
    int                       mFrameW = 0, mFrameH = 0;
    bool                      mRoomMode = false;
    bool                      mTitleMode = false;
    std::vector<sStamp>       mStamps;
    std::vector<uint8_t>      mCover;      // 320x200

    std::map<std::string, sTexture*>  mTextures;      // key "gfx_12" / "spr_3" / tinted "gfx_12#5"
    std::map<std::string, bool>       mMissing;
    std::map<int, sTintRule>          mTintGfx, mTintSpr;
    std::map<int, sLightRule>         mLightGfx;
    float                             mBackdropDim = 1.0f;

    sTexture   *textureGet(const std::string &pName, int pW, int pH, int pTint);
    sTexture   *loadScaled(const std::string &pFile, int pW, int pH);
    void        blit(const sTexture *pTex, int pX, int pY, const uint8_t *pMask = nullptr, int pMaskW = 0);
    void        fillBlock(int pX, int pY, int pW, int pH, uint32_t pColor);
    void        configLoad();
    bool        stampValid(const sStamp &pStamp, const uint8_t *pBitmap) const;

public:
    static cHDRenderer &get();

    bool        init(SDL_Renderer *pRenderer, const std::string &pDataPath);
    bool        enabled() const { return mEnabled; }

    void        stampsClear();
    void        stampAdd(int pId, int pPosX, int pPosY, const uint8_t *pImage);
    void        roomModeSet(bool pOn) { mRoomMode = pOn; }
    void        titleModeSet(bool pOn) { mTitleMode = pOn; }

    // Build the HD frame from the original engine state
    void        compose(cScreenSurface *pSurface, cScreenSurface *pBitmap, const uint8_t *pBitmapMemory,
                        const uint8_t *pColorData, const uint8_t *pColorRam,
                        cSprite **pSprites, const std::vector<sBackgroundColor> &pBackground, bool pTextScreen);
    void        present(SDL_Renderer *pRenderer, int pSrcX, int pSrcY, int pSrcW, int pSrcH);
};

#endif
