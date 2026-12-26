import numpy as np
import soundcard as sc
from scipy.signal import iirnotch, lfilter

FS = 46000        # sample rate
F0 = 4740         # notch centre frequency in Hz
Q = 60            # higher Q = narrower notch (about 158 Hz wide here)
BLOCK = 2028     # frames per block (lower = less latency, more CPU)
CHANNELS = 2

# Design the notch filter (second-order IIR)
b, a = iirnotch(F0, Q, FS)

# Capture from the virtual cable's loopback (system audio input)
# On Windows, "CABLE Output" is the cable you set as default playback
capture_dev = sc.get_microphone("CABLE Input ", include_loopback=True)
# Play to your real speakers
playback_dev = sc.get_speaker("Headphones")   # use the exact name from sc.all_speakers()

# Filter state, one column per channel, carried across blocks so there are no clicks
zi = np.zeros((max(len(a), len(b)) - 1, CHANNELS))

print(f"Notching {F0} Hz. Press Ctrl+C to stop.")
try:
    with capture_dev.recorder(samplerate=FS, channels=CHANNELS, blocksize=BLOCK) as rec, \
         playback_dev.player(samplerate=FS, channels=CHANNELS, blocksize=BLOCK) as player:
        while True:
            data = rec.record(numframes=BLOCK)              # float32, shape (BLOCK, 2)
            filtered, zi = lfilter(b, a, data, axis=0, zi=zi)
            player.play(filtered.astype(np.float32))
except KeyboardInterrupt:
    print("Stopped.")