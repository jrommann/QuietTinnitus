"""Tinnitus frequency finder: self-administered pitch matching.

Plays tones through the default output device; you adjust the frequency
until its pitch matches your tinnitus. The median of several trials is
offered as the new notch frequency in settings.json.

Run with: python find_frequency.py
Research basis: docs/tinnitus-frequency-finder-plan.md
"""
import time

import numpy as np
import soundcard as sc

import main

MIN_FREQ_HZ = 250        # useful, safe lower bound for matching
MAX_FREQ_HZ = 8000       # above this, notched-sound therapy showed no benefit (PLoS One 2011)
AMPLITUDE = 0.25         # keep well under half volume for hearing safety
BURST_SECONDS = 1.5      # short tone bursts with gaps, not continuous exposure
SESSION_SECONDS = 300    # hard cap for the whole session
TRIAL_START_FREQUENCIES = [1000, 500, 2000, 4000, 8000]  # unanchor from trial to trial


def clamp_frequency(freq):
    return max(MIN_FREQ_HZ, min(MAX_FREQ_HZ, int(round(freq))))


def step_frequency(freq, direction):
    """Move by ~5% (musically even steps), at least 10 Hz."""
    return clamp_frequency(freq + direction * max(10, round(freq * 0.05)))


def generate_tone(freq_hz, num_frames, samplerate, amplitude=AMPLITUDE):
    """Stereo float32 sine burst."""
    t = np.arange(num_frames) / samplerate
    tone = amplitude * np.sin(2 * np.pi * freq_hz * t)
    return np.column_stack([tone, tone]).astype(np.float32)


def aggregate_matches(frequencies):
    """Median of the trial matches — robust to one careless trial."""
    return int(np.median(frequencies))


def run_match_trial(freq, samplerate, play, deadline):
    """One pitch-matching trial; returns the marked frequency, or None."""
    while time.perf_counter() < deadline:
        play(generate_tone(freq, int(BURST_SECONDS * samplerate), samplerate))
        cmd = input(f"[{freq} Hz] (+/- step, s <hz> set, m = match, q = quit): ").strip().lower()
        if cmd == 'm':
            return freq
        if cmd == 'q':
            return None
        if cmd == '+':
            freq = step_frequency(freq, 1)
        elif cmd == '-':
            freq = step_frequency(freq, -1)
        elif cmd.startswith('s'):
            parts = cmd.split()
            if len(parts) == 2 and parts[1].isdigit():
                freq = clamp_frequency(parts[1])
            else:
                print("Usage: s <hz>, e.g. 's 4000'")
        # anything else is ignored and the tone keeps playing
    return None


def run_finder():
    print('This is a self-administered pitch match — NOT a hearing test or diagnosis.')
    print('Use a quiet room and comfortable volume; stop if anything hurts.')
    print('For persistent or one-sided tinnitus, see a doctor or audiologist.')
    if input('Proceed? [y/N] ').strip().lower() != 'y':
        print('Cancelled.')
        return

    samplerate = main.detect_sample_rate()
    speaker = sc.default_speaker()
    deadline = time.perf_counter() + SESSION_SECONDS
    matches = []

    with speaker.player(samplerate=samplerate, channels=2, blocksize=main.BLOCK_FRAMES) as pl:
        for trial, start in enumerate(TRIAL_START_FREQUENCIES, 1):
            if time.perf_counter() >= deadline:
                print('Session time cap reached.')
                break
            print(f"\nTrial {trial}/{len(TRIAL_START_FREQUENCIES)} — starting at {start} Hz.")
            print('Listen for your tinnitus pitch; adjust until the tone matches it.')
            match = run_match_trial(start, samplerate, pl.play, deadline)
            if match is None:
                print('Trial skipped.')
            else:
                matches.append(match)
                print(f'Marked {match} Hz.')

    if not matches:
        print('No matches recorded — nothing saved.')
        return

    result = aggregate_matches(matches)
    print(f'\nMedian match: {result} Hz (trials: {matches})')
    if len(matches) < len(TRIAL_START_FREQUENCIES):
        print('Note: if the tone never matched, your tinnitus may sit above 8 kHz,')
        print('where notched-sound therapy showed little benefit (PLoS One 2011).')
    if input(f'\nSave {result} Hz as the notch frequency? [y/N] ').strip().lower() == 'y':
        settings = main.load_settings()
        settings['notch_freq_hz'] = result
        main.save_settings(settings)
        print(f'Saved: settings.json notch_freq_hz = {result}')
    else:
        print('Not saved.')


if __name__ == '__main__':
    try:
        run_finder()
    except KeyboardInterrupt:
        print('\nStopped.')