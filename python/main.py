import numpy as np
import soundcard as sc
import sounddevice as sd  # used only to query the device sample rate
from scipy.signal import iirnotch, lfilter

# Audio stream settings
def detect_sample_rate():
    """Native sample rate of the default output device.

    The capture side may run at a different native rate; WASAPI shared mode
    resamples it to whatever rate the stream uses, so we standardise on the
    output device's rate — that is what the listener hears.
    """
    rate = sd.query_devices(kind='output').get('default_samplerate')
    return int(rate) if rate else 48000  # fallback if the OS reports no rate

SAMPLE_RATE_HZ = detect_sample_rate()
NOTCH_FREQ_HZ = 4740     # centre frequency of the notch — the tinnitus frequency to attenuate
NOTCH_Q = 60             # filter sharpness; higher Q = narrower notch (~158 Hz wide at Q=60)
# Audio frames processed per block; lower = less latency, more CPU.
# Keep >= 100 ms (4410 @ 44.1 kHz): small buffers overrun on some USB mics
# (e.g. Yeti), making WASAPI drop packets and spam "data discontinuity" warnings.
BLOCK_FRAMES = 4410
NUM_CHANNELS = 2         # stereo

# Design the notch filter (second-order IIR)
b, a = iirnotch(NOTCH_FREQ_HZ, NOTCH_Q, SAMPLE_RATE_HZ)

def choose_input_source():
    """Numbered menu of available input sources (mics + speaker loopback)."""
    sources = sc.all_microphones(include_loopback=True)
    for i, s in enumerate(sources, 1):
        print(f"{i}. {s.name}")
    while True:
        choice = input(f"Select input source [1-{len(sources)}]: ")
        if choice.isdigit() and 1 <= int(choice) <= len(sources):
            return sc.get_microphone(sources[int(choice) - 1].name, include_loopback=True)
        print("Invalid choice, try again.")

# Capture from the selected input source (e.g. a virtual cable's loopback)
capture_dev = choose_input_source()
# Play to the default output device
playback_dev = sc.default_speaker()

# Filter state, one column per channel, carried across blocks so there are no clicks
zi = np.zeros((max(len(a), len(b)) - 1, NUM_CHANNELS))

print(f"Notching {NOTCH_FREQ_HZ} Hz. Press Ctrl+C to stop.")
try:
    with capture_dev.recorder(samplerate=SAMPLE_RATE_HZ, channels=NUM_CHANNELS, blocksize=BLOCK_FRAMES) as rec, \
         playback_dev.player(samplerate=SAMPLE_RATE_HZ, channels=NUM_CHANNELS, blocksize=BLOCK_FRAMES) as player:
        while True:
            data = rec.record(numframes=BLOCK_FRAMES)       # float32, shape (BLOCK_FRAMES, 2)
            filtered, zi = lfilter(b, a, data, axis=0, zi=zi)
            player.play(filtered.astype(np.float32))
except KeyboardInterrupt:
    print("Stopped.")