/*
 *  The Castles of Dr. Creep - HD Edition
 *  Touch controls (Android): a virtual pad drawn in the black bars at the sides of the game
 *  picture (or over its corners when the screen is not wide enough), driving player 1.
 *
 *  Left: d-pad (8 directions) and Menu (F1). Right: Action, Door and Back (Escape).
 *  A tap on the game picture counts as a key press ("press any key", map, menus).
 *  Enabled on Android, or elsewhere with DRCREEP_TOUCH=1 (mouse events become touches).
 */
#pragma once

#include <SDL.h>
#include <map>
#include <string>
#include <vector>

class cHDTouch {
public:
    static cHDTouch &get() { static cHDTouch t; return t; }

    bool enabled() const { return mEnabled; }
    bool sideRoom() const { return mEnabled && mOutW > 0 && !mOverGame; }   // buttons in side bars
    void init();                                     // before the window is created (hints)
    void event(const SDL_Event &pEvent);             // SDL_FINGER* events
    void draw(SDL_Renderer *pRenderer);              // after the frame, before present

private:
    enum { B_LEFT, B_RIGHT, B_UP, B_DOWN, B_ACTION, B_DOOR, B_MENU, B_BACK, B_COUNT };
    struct sFinger { float x, y; int target; };      // target: -1 game picture, 0 d-pad, 1+ button
    struct sCircle { float x, y, r; };
    struct sTex { SDL_Texture *tex = nullptr; int w = 0, h = 0; };

    bool                          mEnabled = false;
    SDL_Renderer                 *mRenderer = nullptr;      // (0.78.1) for the logical size
    int                           mOutW = 0, mOutH = 0;     // layout computed for this size
    sCircle                       mPad, mBtn[4];             // action, door, menu, back
    std::map<SDL_FingerID, sFinger> mFingers;
    bool                          mState[B_COUNT] = {};
    uint32_t                      mPressT[B_COUNT] = {};    // (0.78.1) a quick tap lasts ~100 ms
    bool                          mHoldPending = false;
    bool                          mOverGame = false;         // no room in the side bars
    SDL_Scancode                  mKeyUp = SDL_SCANCODE_UNKNOWN;   // hint bar key to release
    uint32_t                      mKeyUpTicks = 0;

    // font for the button labels (stb_truetype, same file as the HD body text)
    std::vector<unsigned char>    mFontData, mFontInfo;
    bool                          mFontOk = false;
    SDL_Renderer                 *mTexRenderer = nullptr;
    int                           mTexSize = 0;
    sTex                          mBase, mBaseOn, mArrow, mArrowOn, mLabel[4], mLabelOn[4];
    // (0.78.3) the hint bar's entries as buttons in the side bars
    struct sChip { float x0, y0, x1, y1; std::string key; };
    std::vector<sChip>            mChips;                    // where they were last drawn
    std::map<std::string, sTex>   mChipTex;                  // by text, state and size
    sTex pillTex(SDL_Renderer *pRenderer, int pW, int pH, uint32_t pFill, uint32_t pRing, uint32_t pInk, const std::string &pText);
    void chipsDraw(SDL_Renderer *pRenderer);
    void keyTap(SDL_Scancode pCode);
    static SDL_Scancode keyCode(const std::string &pKey);

    // (0.78.1) The renderer rewrites finger positions to its logical area and clamps those in
    // the side bars to its edges, where the buttons are: an event watch added before the
    // renderer exists keeps the raw positions (window 0..1), handled on the main thread.
    struct sRaw { Uint32 type; SDL_FingerID id; float x, y; };
    std::vector<sRaw>             mRaw;
    SDL_mutex                    *mRawLock = nullptr;
    static int SDLCALL rawWatch(void *pUser, SDL_Event *pEvent);
    void rawPump();
    void finger(const sRaw &pRaw);

    void layout(int pW, int pH);
    int  hit(float pX, float pY) const;              // -1 none/game, 0 d-pad, 1..4 buttons
    void update();                                   // finger set -> mState -> player input
    void texturesMake(SDL_Renderer *pRenderer, int pPadR, int pBtnR);
    void texturesFree();
    sTex circleTex(SDL_Renderer *pRenderer, int pR, uint32_t pFill, float pFillA, uint32_t pRing, const std::string &pText, int pTextPx);
    sTex arrowTex(SDL_Renderer *pRenderer, int pS, float pA);
};
