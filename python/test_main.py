"""Verify the notch filter modifies audio correctly.

Run with: python test_main.py
No audio hardware needed — uses synthetic signals.
"""
import numpy as np

import main

FS = 44100
NOTCH_HZ = 4740
Q = 60


def sine(freq, secs=1.0):
    t = np.arange(int(secs * FS)) / FS
    return np.sin(2 * np.pi * freq * t)


def steady(x, frac=0.5):
    """Drop the filter's startup transient."""
    return x[int(len(x) * frac):]


def rms(x):
    return np.sqrt((x ** 2).mean())


def test_notch_attenuates_target_frequency():
    b, a = main.build_filter(NOTCH_HZ, Q, FS)
    x = sine(NOTCH_HZ)[:, None]
    zi = np.zeros((max(len(a), len(b)) - 1, 1))
    y, _ = main.filter_block(b, a, x, zi)
    reduction_db = 20 * np.log10(rms(steady(y)) / rms(steady(x)))
    assert reduction_db < -30, f'notch only attenuated {-reduction_db:.1f} dB, expected more than 30 dB'


def test_passband_frequency_is_preserved():
    b, a = main.build_filter(NOTCH_HZ, Q, FS)
    x = sine(1000)[:, None]
    zi = np.zeros((max(len(a), len(b)) - 1, 1))
    y, _ = main.filter_block(b, a, x, zi)
    ratio = rms(steady(y)) / rms(steady(x))
    assert 0.98 < ratio < 1.02, f'1000 Hz amplitude changed to {ratio:.3f}, expected ~1.0'


def test_blockwise_processing_matches_single_pass():
    """State carried across blocks must equal one-shot filtering (no clicks)."""
    b, a = main.build_filter(NOTCH_HZ, Q, FS)
    x = (sine(NOTCH_HZ) + 0.5 * sine(1000))[:, None] * np.ones((1, 2))  # stereo
    zi_ref = np.zeros((max(len(a), len(b)) - 1, 2))
    y_ref, _ = main.filter_block(b, a, x, zi_ref)
    zi = np.zeros_like(zi_ref)
    parts = []
    for i in range(0, len(x), main.BLOCK_FRAMES):
        y, zi = main.filter_block(b, a, x[i:i + main.BLOCK_FRAMES], zi)
        parts.append(y)
    y_blocks = np.vstack(parts)
    assert np.allclose(y_ref, y_blocks, atol=1e-6), 'blockwise output differs from single pass'


if __name__ == '__main__':
    tests = [fn for name, fn in sorted(globals().items()) if name.startswith('test_')]
    for fn in tests:
        fn()
        print(f'PASS {fn.__name__}')
    print(f'{len(tests)} tests passed')