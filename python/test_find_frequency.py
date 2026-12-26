"""Unit tests for the frequency finder's pure logic. Run: python test_find_frequency.py"""
import numpy as np

import find_frequency as ff


def test_clamp_frequency():
    assert ff.clamp_frequency(100) == ff.MIN_FREQ_HZ
    assert ff.clamp_frequency(99999) == ff.MAX_FREQ_HZ
    assert ff.clamp_frequency(4740) == 4740


def test_step_frequency():
    up = ff.step_frequency(1000, 1)
    down = ff.step_frequency(1000, -1)
    assert 1000 < up < 1100 and 900 < down < 1000
    assert ff.step_frequency(ff.MIN_FREQ_HZ, -1) == ff.MIN_FREQ_HZ  # clamped at floor
    assert ff.step_frequency(ff.MAX_FREQ_HZ, 1) == ff.MAX_FREQ_HZ   # clamped at ceiling


def test_generate_tone():
    tone = ff.generate_tone(4740, 4410, 44100)
    assert tone.shape == (4410, 2)
    assert np.array_equal(tone[:, 0], tone[:, 1])      # stereo identical
    assert np.abs(tone).max() <= ff.AMPLITUDE + 1e-6   # level cap respected
    mono = tone[:, 0].astype(float)
    spec = np.abs(np.fft.rfft(mono * np.hanning(len(mono))))
    freqs = np.fft.rfftfreq(len(mono), 1 / 44100)
    peak = freqs[np.argmax(spec)]
    assert abs(peak - 4740) < 50, f'peak at {peak} Hz, expected ~4740'


def test_aggregate_matches():
    assert ff.aggregate_matches([1000, 2000, 3000]) == 2000
    assert ff.aggregate_matches([1000, 1000, 5000, 1000, 1000]) == 1000  # outlier rejected


if __name__ == '__main__':
    tests = [fn for name, fn in sorted(globals().items()) if name.startswith('test_')]
    for fn in tests:
        fn()
        print(f'PASS {fn.__name__}')
    print(f'{len(tests)} tests passed')