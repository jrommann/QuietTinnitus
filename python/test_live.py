"""Live audio test: injects a test tone through the virtual cable and
verifies the real capture -> notch pipeline modifies it correctly.

Run with: python test_live.py
Requires the virtual cable; skips gracefully if it is not present.
Note: this plays a short quiet tone into the cable, so anything routed
through it (e.g. Spotify) will hear it for a few seconds.
"""
import threading
import time
import warnings

import numpy as np
import soundcard as sc

import main

FS = 44100          # both endpoints resample to the cable's native rate, pitch preserved
PASS_HZ = 1000      # a frequency well outside the notch, must survive
LEVEL = 0.2         # tone amplitude, kept quiet
SECS = 4            # capture duration


def band_energy(x, freq, width=20):
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x))))
    f = np.fft.rfftfreq(len(x), 1 / FS)
    return spec[(f > freq - width) & (f < freq + width)].sum()


def find_cable():
    settings = main.load_settings()
    capture = next((m for m in sc.all_microphones(include_loopback=True)
                    if m.name == settings['audio_source']), None)
    inject = next((s for s in sc.all_speakers() if s.name.startswith('CABLE Input')), None)
    return settings, capture, inject


def main_test():
    settings, capture, inject = find_cable()
    if capture is None:
        print(f"SKIP: configured audio source '{settings['audio_source']}' not found")
        return
    if inject is None:
        print('SKIP: no "CABLE Input" playback endpoint found (is the cable installed?)')
        return

    notch_hz = settings['notch_freq_hz']
    b, a = main.build_filter(notch_hz, settings['notch_q'], FS)

    # Test signal: a sine at the notch frequency plus one in the passband
    t = np.arange(int(SECS * FS)) / FS
    tone = (LEVEL * np.sin(2 * np.pi * notch_hz * t)
            + LEVEL * np.sin(2 * np.pi * PASS_HZ * t))
    tone = np.column_stack([tone, tone]).astype(np.float32)

    # The cable capture can report transient dropouts while the tone starts;
    # they do not affect the analysis below.
    warnings.filterwarnings('ignore', message='data discontinuity')
    with capture.recorder(samplerate=FS, channels=2, blocksize=main.BLOCK_FRAMES) as rec, \
         inject.player(samplerate=FS, channels=2, blocksize=main.BLOCK_FRAMES) as pl:

        stop = threading.Event()

        def feed():
            for i in range(0, len(tone), main.BLOCK_FRAMES):
                if stop.is_set():
                    return
                pl.play(tone[i:i + main.BLOCK_FRAMES])

        feeder = threading.Thread(target=feed, daemon=True)
        feeder.start()
        time.sleep(0.3)  # let the tone reach the capture side
        raw = rec.record(numframes=int((SECS - 0.3) * FS))
        stop.set()
        feeder.join(timeout=2)  # stop before the player closes

    # Drop capture startup and filter transient before analysing
    raw = raw[int(0.5 * FS):]
    zi = np.zeros((max(len(a), len(b)) - 1, 2))
    filtered, _ = main.filter_block(b, a, raw, zi)

    assert np.sqrt((raw ** 2).mean()) > 1e-3, 'no signal captured from the cable'

    raw_notch, fil_notch = band_energy(raw[:, 0], notch_hz), band_energy(filtered[:, 0], notch_hz)
    raw_pass, fil_pass = band_energy(raw[:, 0], PASS_HZ), band_energy(filtered[:, 0], PASS_HZ)
    assert fil_notch < 0.5 * raw_notch, \
        f'notch band not attenuated in live audio: {fil_notch:.1f} vs {raw_notch:.1f}'
    assert 0.7 * raw_pass < fil_pass < 1.4 * raw_pass, \
        f'passband altered: {fil_pass:.1f} vs {raw_pass:.1f}'

    print(f'PASS live test: {notch_hz} Hz band attenuated '
          f'({raw_notch:.0f} -> {fil_notch:.0f}), {PASS_HZ} Hz preserved '
          f'({raw_pass:.0f} -> {fil_pass:.0f})')


if __name__ == '__main__':
    main_test()