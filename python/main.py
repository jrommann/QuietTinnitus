import json
from pathlib import Path

import numpy as np
import soundcard as sc
import sounddevice as sd  # used only to query the device sample rate
from scipy.signal import iirnotch, lfilter

SETTINGS_FILE = Path(__file__).with_name('settings.json')
DEFAULT_SETTINGS = {
    'notch_freq_hz': 4740,   # centre frequency of the notch — the tinnitus frequency to attenuate
    'notch_q': 60,           # filter sharpness; higher Q = narrower notch (~158 Hz wide at Q=60)
    'audio_source': 'CABLE Output (VB-Audio Virtual Cable)',  # exact soundcard device name
}

# Audio frames processed per block; lower = less latency, more CPU.
# Keep >= 100 ms (4410 @ 44.1 kHz): small buffers overrun on some USB mics
# (e.g. Yeti), making WASAPI drop packets and spam "data discontinuity" warnings.
BLOCK_FRAMES = 4410
NUM_CHANNELS = 2         # stereo


def load_settings():
    """Load settings.json. If the file is missing, ask for the notch settings
    (blank input keeps the default) and save the result."""
    if SETTINGS_FILE.exists():
        try:
            return {**DEFAULT_SETTINGS, **json.loads(SETTINGS_FILE.read_text(encoding='utf-8'))}
        except (json.JSONDecodeError, OSError) as e:
            print(f'Could not read settings.json ({e}), using defaults.')
    settings = dict(DEFAULT_SETTINGS)
    for key, prompt in (('notch_freq_hz', 'Notch frequency in Hz'), ('notch_q', 'Notch Q')):
        while True:
            raw = input(f"{prompt} [{settings[key]}] (blank = default): ")
            if raw.strip() == '':
                break
            try:
                settings[key] = int(raw)
                break
            except ValueError:
                print('Please enter a whole number.')
    save_settings(settings)
    return settings


def save_settings(settings):
    SETTINGS_FILE.write_text(json.dumps(settings, indent=2) + '\n', encoding='utf-8')


def detect_sample_rate():
    """Native sample rate of the default output device.

    The capture side may run at a different native rate; WASAPI shared mode
    resamples it to whatever rate the stream uses, so we standardise on the
    output device's rate — that is what the listener hears.
    """
    rate = sd.query_devices(kind='output').get('default_samplerate')
    return int(rate) if rate else 48000  # fallback if the OS reports no rate


def build_filter(notch_freq_hz, notch_q, samplerate):
    """Design the second-order IIR notch filter; returns (b, a) coefficients."""
    return iirnotch(notch_freq_hz, notch_q, samplerate)


def filter_block(b, a, data, zi):
    """Apply the notch to one block (frames × channels), carrying filter state."""
    return lfilter(b, a, data, axis=0, zi=zi)


def choose_input_source(settings):
    """Use the saved audio source if still available, else show a numbered
    menu of input sources (mics + speaker loopback) and save the choice."""
    sources = sc.all_microphones(include_loopback=True)
    saved = settings.get('audio_source')
    match = next((s for s in sources if s.name == saved), None)
    if match is None:
        for i, s in enumerate(sources, 1):
            print(f"{i}. {s.name}")
        while True:
            choice = input(f"Select input source [1-{len(sources)}]: ")
            if choice.isdigit() and 1 <= int(choice) <= len(sources):
                match = sources[int(choice) - 1]
                break
            print("Invalid choice, try again.")
        settings['audio_source'] = match.name
        save_settings(settings)
    return sc.get_microphone(match.name, include_loopback=True)


def main():
    settings = load_settings()
    sample_rate = detect_sample_rate()
    notch_freq = settings['notch_freq_hz']
    notch_q = settings['notch_q']

    b, a = build_filter(notch_freq, notch_q, sample_rate)
    # Capture from the selected input source (e.g. a virtual cable's loopback)
    capture_dev = choose_input_source(settings)
    # Play to the default output device
    playback_dev = sc.default_speaker()

    # Filter state, one column per channel, carried across blocks so there are no clicks
    zi = np.zeros((max(len(a), len(b)) - 1, NUM_CHANNELS))

    print('Settings:')
    print(f'  notch frequency: {notch_freq} Hz')
    print(f'  notch Q:         {notch_q}')
    print(f'  audio source:    {capture_dev.name}')
    print(f'  output:          {playback_dev.name} @ {sample_rate} Hz')
    print('Press Ctrl+C to stop.')
    try:
        with capture_dev.recorder(samplerate=sample_rate, channels=NUM_CHANNELS, blocksize=BLOCK_FRAMES) as rec, \
             playback_dev.player(samplerate=sample_rate, channels=NUM_CHANNELS, blocksize=BLOCK_FRAMES) as player:
            while True:
                data = rec.record(numframes=BLOCK_FRAMES)       # float32, shape (BLOCK_FRAMES, 2)
                filtered, zi = filter_block(b, a, data, zi)
                player.play(filtered.astype(np.float32))
    except KeyboardInterrupt:
        print("Stopped.")


if __name__ == '__main__':
    main()