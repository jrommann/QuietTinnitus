# Tinnitus

A Python program for notched audio: it takes an audio source in, applies a filter to notch out a selected frequency range, and re-outputs the audio.

## How it works

Audio is routed through the program using virtual audio cables:

1. System/app audio is sent to a **virtual input cable**
2. The Python program reads from it, applies a notch filter on the selected frequency range, and writes the result to a **virtual output cable**
3. Monitoring/apps listen to the **virtual output cable**

## Requirements

- Python 3
- A pair of virtual audio cables (e.g. VB-Cable on Windows)
- Python audio libraries (e.g. `sounddevice`, `scipy`)

## Layout

- `python/` — the Python program