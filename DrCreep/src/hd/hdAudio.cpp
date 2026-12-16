/*
 *  The Castles of Dr. Creep - modern audio (see hdAudio.h)
 */
#include "hdAudio.h"
#include <cstdlib>
#include <cstdio>

#include <fstream>
#include <sstream>
#include <algorithm>
#include <cmath>

// single-file public domain Ogg Vorbis decoder (implementation compiled here)
#include "stb_vorbis.c"

static const int kRate = 44100;

cHDAudio &cHDAudio::get() {
    static cHDAudio instance;
    return instance;
}

cHDAudio::~cHDAudio() {
    if (mDevice)
        SDL_CloseAudioDevice(mDevice);
    if (mLock)
        SDL_DestroyMutex(mLock);
    if (mStream)
        stb_vorbis_close(mStream);
}

// audio.txt: "volume_musica V" | "volume_effetti V" | "musica titolo|gioco FILE..." | "effetto N FILE"
void cHDAudio::configLoad() {
    std::ifstream f(mPath + "audio.txt");
    std::string line;
    while (std::getline(f, line)) {
        size_t hash = line.find('#');
        if (hash != std::string::npos) line = line.substr(0, hash);
        std::istringstream ss(line);
        std::string key;
        if (!(ss >> key)) continue;
        if (key == "volume_musica") {
            ss >> mMusicVolume;
        } else if (key == "volume_effetti") {
            ss >> mEffectVolume;
        } else if (key == "musica") {
            std::string which, file;
            ss >> which;
            int mode = which == "titolo" ? eMusic_Title : which == "gioco" ? eMusic_Game : -1;
            if (mode < 0) continue;
            while (ss >> file) {
                std::ifstream probe(mPath + file);
                if (probe.good()) mPlaylist[mode].push_back(mPath + file);
            }
        } else if (key == "effetto") {
            int id; std::string file;
            if (!(ss >> id >> file) || id < 0 || id > 99) continue;     // (0.67.7) was 63: moans 64-69 and the gurgles were never loaded
            if ((int)mEffects.size() <= id) mEffects.resize(id + 1);
            sampleLoad(mPath + file, mEffects[id]);
        }
    }
    mMusicVolume = std::max(0.0f, std::min(1.0f, mMusicVolume));
    mEffectVolume = std::max(0.0f, std::min(1.0f, mEffectVolume));
}

// Whole file to mono 44.1 kHz (linear resampling if needed)
bool cHDAudio::sampleLoad(const std::string &pFile, sSample &pOut) {
    int channels = 0, rate = 0;
    short *data = nullptr;
    int frames = stb_vorbis_decode_filename(pFile.c_str(), &channels, &rate, &data);
    if (frames <= 0 || !data)
        return false;
    std::vector<int16_t> mono(frames);
    for (int i = 0; i < frames; ++i) {
        int s = 0;
        for (int c = 0; c < channels; ++c) s += data[i * channels + c];
        mono[i] = (int16_t)(s / channels);
    }
    free(data);
    if (rate != kRate && rate > 0) {
        size_t n = (size_t)((double)frames * kRate / rate);
        pOut.data.resize(n);
        for (size_t i = 0; i < n; ++i) {
            double p = (double)i * rate / kRate;
            size_t a = (size_t)p; double t = p - a;
            int16_t s0 = mono[std::min(a, mono.size() - 1)], s1 = mono[std::min(a + 1, mono.size() - 1)];
            pOut.data[i] = (int16_t)(s0 + (s1 - s0) * t);
        }
    } else {
        pOut.data.swap(mono);
    }
    return true;
}

bool cHDAudio::init(const std::string &pDataPath) {
    mPath = pDataPath + "audio/";
    std::ifstream probe(mPath + "audio.txt");
    if (!probe.good())
        return false;
    probe.close();
    configLoad();
    mLock = SDL_CreateMutex();

    SDL_AudioSpec want, have;
    SDL_zero(want);
    want.freq = kRate;
    want.format = AUDIO_S16SYS;
    want.channels = 2;
    want.samples = 1024;
    want.callback = callback;
    want.userdata = this;
    mDevice = SDL_OpenAudioDevice(NULL, 0, &want, &have, 0);
    mEnabled = true;
    if (!mDevice) {
        // Some audio drivers allow a single open device: mix into the SID one instead
        mExternal = true;
        return true;
    }
    SDL_PauseAudioDevice(mDevice, 0);
    return true;
}

bool cHDAudio::effectPlay(int pId) {
    if (!mEnabled || pId < 0 || pId >= (int)mEffects.size() || mEffects[pId].data.empty())
        return false;
    static const bool log = getenv("DRCREEP_LOG") != nullptr;   // test aid
    if (log) { printf("SFX %d\n", pId); fflush(stdout); }
    SDL_LockMutex(mLock);
    // As on the C64, an effect does not restart while it is still playing
    bool playing = std::any_of(mVoices.begin(), mVoices.end(), [&](const sVoice &v) { return v.effect == pId; });
    if (!playing && mVoices.size() < 8)
        mVoices.push_back({ pId, 0 });
    SDL_UnlockMutex(mLock);
    return true;
}

bool cHDAudio::effectPlaying(int pId) {
    if (!mEnabled) return false;
    SDL_LockMutex(mLock);
    bool playing = std::any_of(mVoices.begin(), mVoices.end(), [&](const sVoice &v) { return v.effect == pId; });
    SDL_UnlockMutex(mLock);
    return playing;
}

void cHDAudio::ambientKeep(int pId, float pGain) {
    if (!effectAvailable(pId)) return;
    SDL_LockMutex(mLock);
    auto it = std::find_if(mAmbients.begin(), mAmbients.end(), [&](const sAmbient &a) { return a.effect == pId; });
    if (it == mAmbients.end()) {
        mAmbients.push_back({ pId, 0, 0.0f, 0.0f, 0 });
        it = mAmbients.end() - 1;
        static const bool log = getenv("DRCREEP_LOG") != nullptr;   // test aid
        if (log) { printf("AMB %d\n", pId); fflush(stdout); }
    }
    it->target = pGain;
    it->until = SDL_GetTicks() + 200;
    SDL_UnlockMutex(mLock);
}

void cHDAudio::effectStop(int pId) {
    if (!mEnabled) return;
    SDL_LockMutex(mLock);
    mVoices.erase(std::remove_if(mVoices.begin(), mVoices.end(), [&](const sVoice &v) { return v.effect == pId; }),
                  mVoices.end());
    SDL_UnlockMutex(mLock);
}

void cHDAudio::musicSet(eMusic pMode) {
    if (!mEnabled)
        return;
    SDL_LockMutex(mLock);
    mWanted = pMode;
    SDL_UnlockMutex(mLock);
}

void cHDAudio::streamOpen(int pMode, size_t pTrack) {
    if (mStream) { stb_vorbis_close(mStream); mStream = nullptr; }
    mMode = pMode;
    if (pMode == eMusic_None || mPlaylist[pMode].empty())
        return;
    // try each piece once, starting from pTrack (an unreadable file is skipped)
    for (size_t n = 0; n < mPlaylist[pMode].size() && !mStream; ++n) {
        mTrack = (pTrack + n) % mPlaylist[pMode].size();
        int err = 0;
        mStream = stb_vorbis_open_filename(mPlaylist[pMode][mTrack].c_str(), &err, nullptr);
    }
    mNext[pMode] = mTrack + 1;                            // the next time this mode starts: next piece
    if (mStream)
        mStreamChannels = stb_vorbis_get_info(mStream).channels;
}

void cHDAudio::callback(void *pUser, Uint8 *pStream, int pLen) {
    cHDAudio *self = static_cast<cHDAudio *>(pUser);
    SDL_LockMutex(self->mLock);
    self->mix((int16_t *)pStream, pLen / 4);
    SDL_UnlockMutex(self->mLock);
}

void cHDAudio::mixExternal(int16_t *pBuffer, int pBytes, int pFreq, int pChannels) {
    if (!external() || pFreq <= 0 || pChannels <= 0)
        return;
    int frames = pBytes / (2 * pChannels);
    // render at 44.1 kHz, then average down to the device rate
    int src = (int)((int64_t)frames * kRate / pFreq) + 1;
    mExtBuf.resize((size_t)src * 2);
    SDL_LockMutex(mLock);
    mix(mExtBuf.data(), src);
    SDL_UnlockMutex(mLock);
    for (int i = 0; i < frames; ++i) {
        int a = (int)((int64_t)i * kRate / pFreq), b = std::max(a + 1, (int)((int64_t)(i + 1) * kRate / pFreq));
        b = std::min(b, src);
        int l = 0, r = 0, n = 0;
        for (int k = a; k < b; ++k, ++n) { l += mExtBuf[(size_t)k * 2]; r += mExtBuf[(size_t)k * 2 + 1]; }
        if (!n) continue;
        l /= n; r /= n;
        for (int c = 0; c < pChannels; ++c) {
            int v = pBuffer[(size_t)i * pChannels + c] + (c == 1 ? r : (pChannels == 1 ? (l + r) / 2 : l));
            pBuffer[(size_t)i * pChannels + c] = (int16_t)std::max(-32768, std::min(32767, v));
        }
    }
}

void cHDAudio::mix(int16_t *pOut, int pFrames) {
    std::vector<float> acc((size_t)pFrames * 2, 0.0f);

    // Music: fade out the current piece when another mode is wanted, then switch
    const float fadeStep = 1.0f / (kRate * 0.8f);
    std::vector<short> buf;
    int done = 0;
    while (done < pFrames) {
        if (mWanted != mMode && (mFade <= 0.0f || !mStream)) {
            streamOpen(mWanted, mNext[mWanted]);
            mFade = 0.0f;
        }
        if (!mStream)
            break;
        int want = pFrames - done;
        buf.resize((size_t)want * 2);
        int got = stb_vorbis_get_samples_short_interleaved(mStream, 2, buf.data(), want * 2);
        if (got <= 0) {                                   // end of piece: next in the playlist
            streamOpen(mMode, mTrack + 1);
            if (!mStream) break;
            continue;
        }
        for (int i = 0; i < got; ++i) {
            if (mWanted != mMode) mFade = std::max(0.0f, mFade - fadeStep);
            else                  mFade = std::min(1.0f, mFade + fadeStep);
            float g = (mMute >= 1 ? 0.0f : mFade * mMusicVolume) / 32768.0f;
            acc[(size_t)(done + i) * 2]     += buf[(size_t)i * 2] * g;
            acc[(size_t)(done + i) * 2 + 1] += buf[(size_t)i * 2 + 1] * g;
        }
        done += got;
        if (mWanted != mMode && mFade <= 0.0f)
            continue;                                     // switch at the next loop
    }

    // Effects
    for (auto &v : mVoices) {
        const std::vector<int16_t> &d = mEffects[v.effect].data;
        float g = (mMute >= 2 ? 0.0f : mEffectVolume) / 32768.0f;
        for (int i = 0; i < pFrames && v.pos < d.size(); ++i, ++v.pos) {
            float s = d[v.pos] * g;
            acc[(size_t)i * 2] += s;
            acc[(size_t)i * 2 + 1] += s;
        }
    }
    mVoices.erase(std::remove_if(mVoices.begin(), mVoices.end(), [&](const sVoice &v) {
        return v.pos >= mEffects[v.effect].data.size(); }), mVoices.end());

    // (0.62.2) looping background sounds, faded in and out over a quarter of a second
    const uint32_t nowMs = SDL_GetTicks();
    for (auto &am : mAmbients) {
        const std::vector<int16_t> &d = mEffects[am.effect].data;
        const float target = (nowMs < am.until && mMute < 2) ? am.target : 0.0f;
        const float step = 1.0f / (0.25f * 44100.0f);
        for (int i = 0; i < pFrames && !d.empty(); ++i) {
            if (am.gain < target) am.gain = std::min(target, am.gain + step);
            else if (am.gain > target) am.gain = std::max(target, am.gain - step);
            float sv = d[am.pos] * am.gain * mEffectVolume / 32768.0f;
            if (++am.pos >= d.size()) am.pos = 0;
            acc[(size_t)i * 2] += sv;
            acc[(size_t)i * 2 + 1] += sv;
        }
        if (target == 0.0f && am.gain == 0.0f) am.effect = -1;
    }
    mAmbients.erase(std::remove_if(mAmbients.begin(), mAmbients.end(), [](const sAmbient &a) { return a.effect < 0; }),
                    mAmbients.end());

    // Soft clip to 16 bit
    for (size_t i = 0; i < acc.size(); ++i) {
        float s = acc[i];
        if (s > 1.0f || s < -1.0f) s = std::tanh(s);
        pOut[i] = (int16_t)(s * 32767.0f);
    }
}
