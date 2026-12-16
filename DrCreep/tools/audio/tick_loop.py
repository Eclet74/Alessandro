#!/usr/bin/env python3
"""(0.71.0, user) The library clock ticking for ever, quietly, under the room.

The SoundDino recording ticks every 0.375 s (a small mantel clock); the big grandfather clock in
the libraries swings its pendulum once a second each way, so its single ticks and tocks are
cut out of the recording and laid one a second, tick and tock in turn, taken from different
places so no two in a row are the same. Eight beats make the loop: it starts and ends in the
quiet between two beats, so it joins without a seam.

usage: tick_loop.py SOURCE.mp3 OUT.wav
"""
import subprocess, sys
import numpy as np

RATE = 44100
BEAT = 1.0                  # s between beats (the pendulum's swing)
BEATS = 8
CUT = 0.30                  # s of each tick kept (attack and ring)


def main(src, out):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', str(RATE),
                                      '-f', 's16le', '-'], capture_output=True, check=True).stdout,
                      np.int16).astype(np.float32) / 32768
    # beat onsets: peaks of the 5 ms envelope at least 0.15 s apart
    hop = RATE // 200
    env = np.convolve(np.abs(a), np.ones(hop) / hop, 'same')[::hop]
    th = env.max() * 0.35
    on = []
    for i in range(1, len(env) - 1):
        if env[i] > th and env[i] >= env[i - 1] and env[i] > env[i + 1]:
            if not on or (i - on[-1]) * hop > 0.15 * RATE:
                on.append(i)
    on = [i * hop for i in on[1:-1]]
    ticks, tocks = on[0::2], on[1::2]
    loop = np.zeros(int(BEATS * BEAT * RATE), np.float32)
    n = int(CUT * RATE)
    pre = int(0.02 * RATE)                    # a little before the peak: the attack
    win = np.ones(n, np.float32)
    f_in, f_out = int(0.004 * RATE), int(0.12 * RATE)
    win[:f_in] = np.sin(np.linspace(0, np.pi / 2, f_in)) ** 2
    win[-f_out:] = np.cos(np.linspace(0, np.pi / 2, f_out)) ** 2
    for b in range(BEATS):
        pool = ticks if b % 2 == 0 else tocks
        s = pool[(b * 5 + 3) % len(pool)] - pre
        piece = a[s:s + n] * win
        at = int((0.1 + b * BEAT) * RATE)
        loop[at:at + n] += piece
    loop -= loop.mean()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(RATE), '-ac', '1', '-i', '-', out],
                   input=loop.tobytes(), check=True)


if __name__ == '__main__':
    main(*sys.argv[1:3])
