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
#include <deque>
#include <map>
#include <stdint.h>
#include <cstring>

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
        int seq = 0;                // drawing order
        std::string label;          // time display (image $93): drawn as text
        bool hole = false;          // an erase mask with an HD "buco_ID" image (see holeAdd)
        int ch = -1;                // text character (ASCII) drawn by StringPrint, -1 = image
        int tcol = 1, tfont = 1;    // its C64 colour and size (1..3 = 8/16/24 pixel rows)
    };
    struct sFont {
        std::vector<unsigned char> data;
        std::vector<unsigned char> info;   // stbtt_fontinfo (opaque here)
        bool ok = false;
    };
    struct sGlyph { int w = 0, h = 0, xoff = 0, yoff = 0; std::vector<uint8_t> a; };
    struct sTextRun { int x, y, w, h, col, font; std::string text; std::vector<uint8_t> cols; bool title; };
    // Scene object with an explicit state, set by the game logic (trapdoors, switches...):
    // drawn as TYPE_STATE.png in the box given by "oggetto TYPE W H DX DY" in hd.txt
    struct sObject { std::string type; int index, cellX, py, state, seq, tint; uint32_t changed = 0, ping = 0;
                     bool inside = false; bool sleeper = false; };   // a sprite overlaps the object's volume (front "presenza" layers)
    struct sObjectRule { int w, h, dx, dy; };
    // Layer of a scene object ("strato" in hd.txt): TYPE_NAME.png (or TYPE_NAME_fN.png when
    // animated), blended normally, additively (light) or by multiplication (shadow, coloured glass),
    // optionally multiplied by the object's lamp colour (exact, see "colore_luce"), drawn behind
    // the sprites or in front of them (glass, flashes), only in some states.
    enum { BLEND_NORMAL, BLEND_ADD, BLEND_MULTIPLY };
    struct sLayer { std::string name; int mode = BLEND_NORMAL; bool colour = false; int frames = 1;
                    float fps = 0; bool front = false; std::vector<int> states;
                    int cond = 0; };   // 0 always, 1 while pinged (objectPing), 2 just after a change (plays once), 3 while NOT pinged, 4 now and then ("occhi")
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
    std::string               mToast; uint32_t mToastT0 = 0, mToastMs = 1800;
    void        toastDraw();
    bool                      mPaused = false;
    std::map<int, int>        mArrowPlayer, mArrowColour;   // (0.59.1) castle map arrows: player, colour when lit      // (0.58.1) game paused with F1 in a room
    void        pauseDraw();
    sTexture   *keyTexture(int pId, sTexture *pTex, int pX, int pY);
    bool                      mScoresMode = false;   // best times screen: initials in capitals, times on the rows
    bool                      mIntroTitle = false;   // intro screen with logo, doors and castle name
    // Intro title scene ("scenetta"): a walkway between two doors in front of the room backdrop;
    // the player comes out of one door and runs to the other chased by a mummy or Frankenstein,
    // across a random element of the game (nothing, a conveyor belt, a trapdoor). Built with the
    // game's own HD images; a new random variant every time the title screen comes back.
    struct sScene {
        uint32_t t0 = 0, last = 0;
        int trap = 0, chaser = 0, walkCol = 4, doorCol[2] = { 5, 5 };
        int who = 0;                          // 0 player 1, 1 player 2, 2 both (player 2 a little later)
        float px = 0, px2 = 0, cx = 0, fallY = 0;   // players / chaser x (C64 pixels), chaser fall
        bool falling = false;
        uint32_t trapOpenAt = 0, pEnter = 0, pEnter2 = 0, cEnter = 0, fallAt = 0;
    } mScene;
    int         mSceneTurn = 0;                // alternates the players between the scene loops
    int         mPlayerCol[2] = { 7, 8 };      // the players' colours (the game's $34D3 / $34D4)
public:
    void        playerColoursSet(int p1, int p2) { mPlayerCol[0] = p1 & 15; mPlayerCol[1] = p2 & 15; }
private:
    // player 2 has its own images (NAME_p2.png, a woman): used when the colour is player 2's
    // and the two players have different colours; falls back to NAME
    std::string playerImage(const std::string &pName, int pColour);
    void        introSceneStart(uint32_t pNow);
    void        introSceneDraw(int S);
    void        sceneSprite(const std::string &pName, float pX, float pY, int pW, int pH,
                            float pScale, float pAlpha, int pClipY, int pTint = -1, int pClipEnd = -1);
    std::vector<sStamp>       mStamps;
    std::vector<sStamp>       mHoles;
    std::vector<uint8_t>      mHoleMap;    // 320x200 bitmap bits cleared by a known hole
    int                       mSeq = 0;
    std::vector<uint8_t>      mCover;      // 320x200

    std::map<std::string, sTexture*>  mTextures;      // key "gfx_12" / "spr_3" / tinted "gfx_12#5"
    std::map<std::string, bool>       mMissing;
    std::map<int, sTintRule>          mTintGfx, mTintSpr;
    std::map<int, sLightRule>         mLightGfx;
    float                             mBackdropDim = 1.0f;
    // Room backdrop kit (stanze.txt, built by tools/hd-pack/roomkit.py): per room a seamless wall
    // tile, pieces (niches with their content, wall pieces) and effects drawn by code
    struct sKitPiece { std::string name; float x = 0, y = 0, w = 0, h = 0; };
    struct sKitFx { int type = 0; std::string name; float x = 0, y = 0, w = 0, h = 0, size = 1, strength = 0,
                    flicker = 0, fps = 10, minS = 3, maxS = 9; uint32_t rgb = 0xFFFFFF; int n = 1, frames = 1;
                    bool blue = false; };
    struct sKitRoom { std::string wall; float wallW = 0, wallH = 0; std::vector<sKitPiece> pieces; std::vector<sKitFx> fx; };
    std::map<std::string, sKitRoom>   mKitRooms;
    std::string                       mKitKey, mKitCacheKey;
    int                               mKitColour = 0;
    sTexture                         *mKitTex = nullptr;
    std::vector<uint32_t>             mKitNext, mKitStart;   // random events: next start, current start (ms)
    uint32_t                          mKitSeed = 12345;
    uint32_t                          mKitLastEvent = 0;     // end of the last random event (ms)
    void        kitLoad();
    bool        kitDraw(int S);                // false: no kit for this room (plain backdrop)
    bool        kitAnimated() const;
    struct sPreload { std::string name; int w, h; };
    std::deque<sPreload>              mPreload;      // (0.72.0) pictures still to read
    void        kitPreloadStep(uint32_t pBudgetMs);
    public: void kitPreload(const std::string &pCastle, int pRoom); private:
    float       kitRand();

    // Depth: images that stay in front of sprites placed "behind the background"
    std::map<int, bool>               mFrontGfx;
    std::map<int, int>                mVariantsGfx;      // gfx ID -> number of variants (gfx_ID_vK)
    std::map<int, int>                mSlabGfx;          // gfx ID -> slab mode ("lastra" in hd.txt)
    std::map<int, std::string>        mMaterials;        // room colour -> material (gfx_ID_NAME, untinted)
    std::vector<sObject>              mObjects;
    struct sMapRoom { int cellX, py, w, h, col; };
    struct sMapDoor { int x0, y0, x1, y1; };
    std::vector<sMapRoom>             mMapRooms;
    std::vector<sMapDoor>             mMapDoors;
    bool                              mMapMode = false;
    bool                              mEscapeMode = false;   // castle escape screen (fuga_sfondo.png)
    std::string                       mPendTime;
    void        mapDraw(int S);

    // HD screens drawn entirely by the renderer: options menu, function key bar, credits
    bool                              mMenuOn = false, mMenuUnlimited = false, mIntroHints = false;
    int                               mMenuSel = -1, mMenuLoaded = -1, mMenuSetting = -1;
    bool                              mCredits = false, mCreditsDone = false;
public:
    // (0.73.0) save and load dialogs: a name to type, or a list of saved games
    struct sDialogItem { std::string name, detail; };
private:
    bool                              mDialogOn = false, mDialogList = false;
    std::string                       mDialogTitle, mDialogText, mDialogHelp;
    std::vector<sDialogItem>          mDialogItems;
    int                               mDialogSel = 0;
    void        dialogDraw(int S);
    // (0.75.0) castle selection: a signpost at a crossroads (bivio.txt, bivio_*.png)
    struct sBoard { std::string key; float x = 0, y = 0, w = 0, h = 0; };
    std::vector<sBoard>               mBoards;           // post order, top first
    float                             mRoad[6] = { 167, 267, 46, 256, 175, 15 };
    bool                              mBivioOn = false;
    std::string                       mBivioSel, mBivioLoaded;
    float                             mBivioWalk = -1;   // < 0 standing; 0..1 walking into the forest
    void        bivioLoad();
    void        introPlaqueDraw(int S);
    void        bivioDraw(int S);
    void        blitScaled(const sTexture *pTex, float pX, float pY, float pK, float pAlpha, float pBright);
    uint32_t                          mCreditsStart = 0;
    void        menuDraw(int S);
    void        hintBar(int S, int pMode);
    struct sHintRect { float x0, y0, x1, y1; std::string key; };
    std::vector<sHintRect>            mHintRects;     // (0.78.0) chips of the last hint bar (touch)
    uint32_t                          mHintTicks = 0;
    public:
    // (0.78.3) touch screens with room at the sides: the hint bar's entries are drawn there as
    // buttons by cHDTouch instead of along the bottom (valid until the next composed frame)
    struct sTouchChip { std::string text, key; bool lit; };
    const std::vector<sTouchChip> &touchChips() const { return mTouchChips; }
    private:
    std::vector<sTouchChip>           mTouchChips;
    bool        touchCrop() const;      // (0.78.3) show only the room's 320x200 area
    float                             mLastSrc[4] = { 0, 0, 366, 272 };  // last frame's source rect (units)
    void        creditsDraw(int S);
    void        roundRect(float x0, float y0, float x1, float y1, float r, uint32_t rgb, float a);
    float       label(sFont &pFont, int pFontNo, const std::string &pText, uint32_t pRgb, float pX, float pBase,
                      float pSize, int pAlign, float pAlpha = 1.0f, bool pShadow = true);
    std::map<std::string, sObjectRule> mObjectRules;
    std::map<std::string, std::vector<sLayer>> mLayers;
    std::map<std::string, bool>       mSyncTypes;
    // Death of the player: animation chosen by the cause ("morte CAUSE FRAMES FPS" in hd.txt)
    struct sDeathAnim { int frames = 1; float fps = 10; };
    std::map<std::string, sDeathAnim> mDeathAnims;
    int                               mDeathW = 65, mDeathH = 40;
    float                             mDeathCX = 32.5f, mDeathFeet = 37.0f;
    struct sDeath { bool active = false, placed = false, left = false; std::string cause;
                    int sprite = -1, colour = -1, other = -1; float x = 0, feetY = 0, floorY = 0, fallTime = 0; uint32_t t0 = 0; };
    sDeath                            mDeath;            // other: Frankenstein's sprite in his bear hug (hidden meanwhile)
    // (0.64.0) a mummy or Frankenstein killed by a lightning machine or the ray gun
    struct sMonsterDeath { std::string anim; float x, feetY; uint32_t t0; };
    std::vector<sMonsterDeath>        mMonsterDeaths;
    // (0.67.1) a monster falling through an open trapdoor, as in the title scene
    struct sMonsterFall { std::string tex; float x, y; uint32_t t0; };
    std::vector<sMonsterFall>         mMonsterFalls;
    void        monsterFallsDraw(int S);
    std::map<std::string, sTexture*>  mFlipped;
    void        deathDraw(cSprite **pSprites, int S);
    void        monsterDeathsDraw(int S);
    // Walking through a door: the player seen from behind goes into the tunnel, or comes out of it
    // seen from the front, scaled in perspective and lit by the colour of the room beyond
    struct sDoorView { float cx = 20, cy = 19, hw = 10.5f, depth = 4.6f; };
    std::map<std::string, sDoorView>  mDoorViews;
    int                               mFigW = 16, mFigH = 24, mFigFrames = 4;
    float                             mFigFeet = 23;
    struct sDoorWalk { bool active = false, in = true, gone = false;
                       int colour = -1, ambient = -1, lastImg = -1;
                       std::string type; float doorX = 0, doorY = 0, x0 = 0, z0 = 0.7f;
                       uint32_t tStep = 0, stepMs = 120, tGone = 0, t0 = 0; int step = 0; };
    sDoorWalk                         mWalk[8];
    // (0.25.0) smooth walk of the mummy and Frankenstein: the drawn position glides between the
    // game's 2-pixel steps and the pose (spr_BASE_cN, 8 per cycle) follows the drawn position
    struct sGait { int base = -1; float fromX = 0, toX = 0, drawX = 0;
                   uint32_t t = 0, period = 40, last = 0;
                   float avg = 60.0f, step = 2.0f; };   // (0.53.2) mean ms per step, px per step
    sGait                             mGait[8];
    int                               mPrevImage[8] = { -1, -1, -1, -1, -1, -1, -1, -1 };  // (0.63.0)
    uint32_t                          mRiseT0[8] = {};   // (0.63.0) mummy getting up after the tomb
    int                               mRiseY0[8] = { -1, -1, -1, -1, -1, -1, -1, -1 };  // (0.66.2) its y lying in the niche
    uint32_t                          mGaitUntil = 0;
    std::map<std::string, float>      mFootX;          // texture -> x of the feet (texture px)
    static int  gaitBase(int pImage);
    float       footX(const std::string &pKey, const sTexture *pTex);
    void        footShadow(float pCx, float pFeetY, int S);
    void        doorWalkUpdate(cSprite **pSprites);
    void        doorWalkDraw(const sDoorWalk &pW, int S);
    float       doorWalkDepth(const sDoorWalk &pW, float &pAlpha) const;
    float       deathLength() const;      // "sincrono TYPE": all objects animate in phase
    uint32_t                          mLampRgb[16];
    bool                              mAnimObjects = false;
    void        objectLayers(const sObject &pObj, bool pFront, int S);
    void        blitBlend(const sTexture *pTex, int pX, int pY, int pMode, uint32_t pRgb);
    std::vector<uint8_t>              mBehindMask;    // HD frame: pixel of a sprite drawn behind
    // Text drawn by the game (StringPrint) rendered with TrueType fonts
    int                               mPendCh = -1, mPendCol = 1, mPendFont = 1;
    sFont                             mFontTitle, mFontBody, mFontGothic;   // (0.75.1) gothic: crossroads
    std::string                       mFontTitleFile = "font/Cinzel-Bold.ttf";
    std::string                       mFontBodyFile = "font/JosefinSans-SemiBold.ttf";
    bool                              mSentenceCase = true;
    std::map<uint64_t, sGlyph>        mGlyphs;

    bool        fontLoad(sFont &pFont, const std::string &pFile);
    const sGlyph *glyphGet(sFont &pFont, int pFontNo, int pCode, int pPx);
    int         textWidth(sFont &pFont, int pFontNo, const std::string &pText, int pPx);
    void        textDraw(sFont &pFont, int pFontNo, const std::string &pText, const std::vector<uint32_t> &pColors, int pX, int pBaseline, int pPx);
    void        textRuns(const uint8_t *pBitmapMemory, std::vector<sTextRun> &pRuns);
    void        blendPixel(int pX, int pY, uint32_t pRgb, float pA);
    sTexture   *textureGet(const std::string &pName, int pW, int pH, int pTint);
    sTexture   *loadScaled(const std::string &pFile, int pW, int pH);
    void        blit(const sTexture *pTex, int pX, int pY, const uint8_t *pMask = nullptr, int pMaskW = 0);
    void        blitSlab(const sTexture *pTex, const sTexture *pTail, int pX, int pY, int pS);
    void        fillBlock(int pX, int pY, int pW, int pH, uint32_t pColor);
    void        smoothPixels(const std::vector<uint8_t> &pCol);
    void        configLoad();
    bool        stampValid(const sStamp &pStamp, const uint8_t *pBitmap) const;

public:
    std::string hintHit(float pNx, float pNy) const; // (0.78.0) touch: hint bar key at a window point (0..1)
    static cHDRenderer &get();

    bool        init(SDL_Renderer *pRenderer, const std::string &pDataPath);
    bool        enabled() const { return mEnabled; }

    void        stampsClear();
    void        stampAdd(int pId, int pPosX, int pPosY, const uint8_t *pImage);
    // Erase mask (screenDraw modes 1/2): if data/hd has buco_ID.png it is drawn as a hole in the
    // HD images below it (e.g. where a pole or a ladder goes through a walkway)
    void        holeAdd(int pId, int pPosX, int pPosY, const uint8_t *pImage);
    // The next image drawn (id 0x95) is the character pCode of a string (cCreep::StringPrint)
    void        textChar(int pCode, int pColor, int pFont, bool pInput = false) {
        // letters, digits and punctuation; other characters (cursor, graphics) keep the C64 look
        if (pCode >= 1 && pCode <= 26) pCode += 'A' - 1;      // screen codes (castle name, high scores)
        bool ok = (pCode >= 'A' && pCode <= 'Z') || (pCode >= '0' && pCode <= '9') || strchr(" .,!?:;'\"-()/&%+=", pCode);
        if (!ok && pInput) { pCode = '_'; ok = true; }        // the input cursor: an HD underscore
        mPendCh = (ok && pCode) ? pCode : -1; mPendCol = pColor; mPendFont = pFont; }
    // State of a scene object (pPosX/pPosY in screenDraw units); a new state replaces the old one
    void        objectSet(const char *pType, int pIndex, int pPosX, int pPosY, int pState, int pTint = -1);
    // like objectSet, but the object follows a moving original (the ray gun's gears)
    void        objectMove(const char *pType, int pIndex, int pPosX, int pPosY, int pState);
    // The player is at the object now (e.g. inside the teleport booth): layers "presenza"
    void        objectPing(const char *pType, int pIndex);
    void        roomModeSet(bool pOn) { mRoomMode = pOn; }
    void        mapModeSet(bool pOn) { mMapMode = pOn; if (pOn) { mArrowPlayer.clear(); mArrowColour.clear(); } }
    void        mapArrowSet(int pSprite, int pPlayer) { mArrowPlayer[pSprite] = pPlayer; mArrowColour.erase(pSprite); }
    void        escapeModeSet(bool pOn) { mEscapeMode = pOn; if (!pOn) mEscapeStats.clear(); }
    std::vector<std::pair<std::string, std::string>> mEscapeStats;   // (0.72.0) end of castle statistics
    void        escapeStatsSet(const std::vector<std::pair<std::string, std::string>> &pRows) { mEscapeStats = pRows; }
    void        escapeStatsDraw(int S);
    struct sMenuEntry { std::string text; int action; };
    std::vector<sMenuEntry>           mMenuItems;
    void        menuSet(bool pOn, const std::vector<sMenuEntry> &pItems, int pSelected, int pLoaded, bool pUnlimited, int pSetting = -1) {
        mMenuOn = pOn; mMenuItems = pItems; mMenuSel = pSetting >= 0 ? -1 : pSelected; mMenuLoaded = pLoaded;
        mMenuUnlimited = pUnlimited; mMenuSetting = pSetting; }
    void        menuOff() { mMenuOn = false; }
    void        introHintsSet(bool pOn) { mIntroHints = pOn; }
    void        pressKeySet(bool pOn) { mPressKey = pOn; }       // (0.61.0) start-up castle picture
    bool        mPressKey = false;
    // the two text lines of the intro title (castle name, prompt): drawn even if their stamps are lost
    std::vector<std::string>          mIntroLines;
    void        introLinesSet(const std::vector<std::string> &pLines) { mIntroLines = pLines; }
    void        creditsStart() { mCredits = true; mCreditsDone = false; mCreditsStart = SDL_GetTicks(); }
    void        creditsStop() { mCredits = false; }
    void        dialogInput(const std::string &pTitle, const std::string &pText, const std::string &pHelp) {
        mDialogOn = true; mDialogList = false; mDialogTitle = pTitle; mDialogText = pText; mDialogHelp = pHelp; }
    void        dialogList(const std::string &pTitle, const std::vector<sDialogItem> &pItems, int pSel, const std::string &pHelp) {
        mDialogOn = true; mDialogList = true; mDialogTitle = pTitle; mDialogItems = pItems; mDialogSel = pSel; mDialogHelp = pHelp; }
    void        dialogOff() { mDialogOn = false; mDialogItems.clear(); }
    // (0.75.0) castle selection screen: pSel / pLoaded are castle names (any case); pWalk < 0
    // while choosing, then 0..1 as the figure walks into the forest
    void        bivioSet(bool pOn, const std::string &pSel = "", const std::string &pLoaded = "", float pWalk = -1);
    bool        bivioAvailable() const { return mEnabled && !mBoards.empty(); }
    std::vector<std::string> bivioOrder() const { std::vector<std::string> v; for (auto &b : mBoards) v.push_back(b.key); return v; }
    bool        dialogOn() const { return mDialogOn; }
    bool        creditsDone() const { return mCreditsDone; }
    bool        animating() const { return mCredits || mDialogOn || mBivioOn || mAnimObjects || mDeath.active || !mMonsterDeaths.empty() || !mMonsterFalls.empty() || doorWalkPlaying() || kitAnimated() || SDL_GetTicks() < mGaitUntil || safeActive() || (mMapMode && !mMapHints.empty()) || !mPreload.empty() || SDL_GetTicks() - mToastT0 < mToastMs + 100; }
    // Room being shown (castle name, room number, room colour): selects its backdrop kit, if any
    void        roomKitSet(const std::string &pCastle, int pRoom, int pColour);
    std::string roomTheme() const;   // (0.62.2) theme of the room's backdrop (wall muro_THEME), or empty
    // true while a player is still walking into a door tunnel (the game waits before leaving the room)
    bool        doorWalkPlaying() const;
    // The player pSprite dies of pCause (fulmine, laser, caduta, mummia, frankie, generico): the HD
    // animation replaces the flashing sprite; pColour = player colour (tint of the frames)
    void        deathStart(const char *pCause, int pSprite, int pColour);
    struct sMapHint { int x, y, w, h; };            // (0.72.0) bitmap px
    std::vector<sMapHint>             mMapHints;
    void        mapHintsSet(const std::vector<sMapHint> &pHints) { mMapHints = pHints; }
    void        safeSet(int pSprite, uint32_t pUntil) { if (pSprite >= 0 && pSprite < 8) mSafeUntil[pSprite] = pUntil; }
    uint32_t    mSafeUntil[8] = {};
    bool        safeActive() const { const uint32_t n = SDL_GetTicks(); for (uint32_t u : mSafeUntil) if (u && n < u) return true; return false; }
    // (0.64.0) monster death (pMonster "mummia" or "frankie", pCause "fulmine" or "laser") where
    // its sprite is now (engine sprite coordinates, as cSprite::mX / mY)
    bool        monsterDeathStart(const char *pMonster, const char *pCause, int pSpriteX, int pSpriteY);  // true: a new scene
    void        monsterFallStart(int pImageID, int pSpriteX, int pSpriteY);   // (0.67.1) through a trapdoor
    // true while the death animation is still playing (the game waits before leaving the room)
    bool        deathPlaying() const;
    void        mapRoom(int pPosX, int pPosY, int pCells, int pRows, int pColor);
    void        timeTextSet(const char *pText) { mPendTime = pText; }
    void        introTitleSet(bool pOn);
    void        scoresModeSet(bool pOn) { mScoresMode = pOn; }
    // A short notice in the top right corner (F6 sound), drawn over any screen by present()
    void        toastShow(const std::string &pText, uint32_t pMs = 1800) { mToast = pText; mToastT0 = SDL_GetTicks(); mToastMs = pMs; }
    void        pauseSet(bool pOn) { mPaused = pOn; }
    void        titleModeSet(bool pOn) { mTitleMode = pOn; }

    // Build the HD frame from the original engine state
    void        compose(cScreenSurface *pSurface, cScreenSurface *pBitmap, const uint8_t *pBitmapMemory,
                        const uint8_t *pColorData, const uint8_t *pColorRam,
                        cSprite **pSprites, const std::vector<sBackgroundColor> &pBackground, bool pTextScreen);
    void        present(SDL_Renderer *pRenderer, int pSrcX, int pSrcY, int pSrcW, int pSrcH);

    // (0.72.0) Frame timing (F9, or DRCREEP_PERF=1 at start): ms spent composing the HD frame
    // (of which the room backdrop and the sprites with what follows them) and showing it,
    // averaged over 2 s, in a corner of the screen and on stdout
    void        perfToggle() { mPerfOn = !mPerfOn; mPerfN = 0; mPerfText.clear(); }
private:
    void        composeFrame(cScreenSurface *pSurface, cScreenSurface *pBitmap, const uint8_t *pBitmapMemory,
                             const uint8_t *pColorData, const uint8_t *pColorRam,
                             cSprite **pSprites, const std::vector<sBackgroundColor> &pBackground, bool pTextScreen);
    void        perfDraw();
    // (0.72.0) gpu mode (sHDSettings::gpuOn): the room backdrop (mKitTex) is a texture of the
    // graphics card drawn under the frame, which is transparent over it (premultiplied blend)
    bool                              mGpuFrame = false;   // this frame is composed for it
    bool                              mGpuBgShown = false; // the backdrop was left to the card
    SDL_Texture                      *mGpuBgTex = nullptr;
    std::string                       mGpuBgKey;
    SDL_BlendMode                     mPremulBlend = SDL_BLENDMODE_INVALID;
    uint32_t    seenAt(int pX, int pY) const;              // the colour shown there (frame over backdrop)
public:
    static bool gpuProbe(SDL_Renderer *pRenderer);        // hardware renderer with the blend mode
private:
    bool                              mPerfOn = false;
    double                            mPerfAcc[4] = {};  // compose, backdrop, sprites on, present (ms)
    uint64_t                          mPerfMark = 0;     // start of the sprites part of this frame
    int                               mPerfN = 0, mPerfFrames = 0;
    uint32_t                          mPerfT0 = 0;
    std::string                       mPerfText;
};

#endif
