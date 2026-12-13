/*
 *  The Castles of Dr. Creep - modern audio
 *  ---------------------------------------
 *  Optional: if data/audio/audio.txt exists, Ogg Vorbis music and sound effects
 *  replace the emulated SID. Effects without a file keep the original SID sound.
 *  Runs on its own SDL audio device, independent from the SID emulation.
 */
#ifndef HD_AUDIO_H
#define HD_AUDIO_H

#include <SDL.h>
#include <string>
#include <vector>
#include <stdint.h>

struct stb_vorbis;

class cHDAudio {
public:
    enum eMusic { eMusic_None = 0, eMusic_Title, eMusic_Game };

private:
    struct sSample { std::vector<int16_t> data; };          // mono, 44.1 kHz
    struct sVoice  { int effect; size_t pos; };

    bool                         mEnabled = false;
    bool                         mExternal = false;          // mixed into the SID device (no 2nd device)
    SDL_AudioDeviceID            mDevice = 0;
    SDL_mutex                   *mLock = nullptr;
    std::vector<int16_t>         mExtBuf;
    std::string                  mPath;
    float                        mMusicVolume = 0.6f, mEffectVolume = 0.9f;

    std::vector<std::string>     mPlaylist[3];
    std::vector<sSample>         mEffects;                   // index = game effect id
    std::vector<sVoice>          mVoices;
    // (0.62.2) looping background sound (the lightning machines' hum): kept on by ambientKeep,
    // faded out when nobody keeps it on any more
    int                          mAmbient = -1;
    size_t                       mAmbientPos = 0;
    float                        mAmbientGain = 0.0f, mAmbientTarget = 0.0f;
    uint32_t                     mAmbientUntil = 0;

    // music stream (touched only with the device locked)
    stb_vorbis                  *mStream = nullptr;
    int                          mStreamChannels = 2;
    int                          mMode = eMusic_None, mWanted = eMusic_None;
    size_t                       mTrack = 0, mNext[3] = { 0, 0, 0 };
    float                        mFade = 0.0f;               // current music gain 0..1

    void        configLoad();
    bool        sampleLoad(const std::string &pFile, sSample &pOut);
    void        streamOpen(int pMode, size_t pTrack);
    void        mix(int16_t *pOut, int pFrames);
    static void callback(void *pUser, Uint8 *pStream, int pLen);

public:
    static cHDAudio &get();
    ~cHDAudio();

    bool        init(const std::string &pDataPath);
    bool        enabled() const { return mEnabled; }
    bool        hasMusic() const { return mEnabled && !mPlaylist[eMusic_Title].empty(); }
    bool        external() const { return mEnabled && mExternal; }

    // External mode: add our mix to the SID device buffer (16 bit signed, any rate/channels)
    void        mixExternal(int16_t *pBuffer, int pBytes, int pFreq, int pChannels);

    bool        effectPlay(int pId);        // true if a modern effect was played
    bool        effectAvailable(int pId) const {
        return mEnabled && pId >= 0 && pId < (int)mEffects.size() && !mEffects[pId].data.empty(); }
    bool        effectPlaying(int pId);     // (0.61.0) still playing
    void        effectStop(int pId);
    void        ambientKeep(int pId, float pGain);  // (0.62.2) call while it should go on (fades after 0.2 s)
    uint32_t    effectMs(int pId) const {  // (0.61.0) length in milliseconds
        return effectAvailable(pId) ? (uint32_t)(mEffects[pId].data.size() * 1000ull / 44100) : 0; }
    void        musicSet(eMusic pMode);
    eMusic      musicGet() const { return (eMusic)mWanted; }

    // F6: 0 = all on, 1 = music off, 2 = music and effects off (also the SID sound)
    int         muteCycle() { mMute = (mMute + 1) % 3; return mMute; }
    int         mute() const { return mMute; }
private:
    int         mMute = 0;
public:
};

#endif
