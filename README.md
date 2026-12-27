# QuietTinnitus

*Developed with AI assistance, human verified.*

A Python program for notched audio: it takes an audio source in, applies a filter to notch out a selected frequency range, and re-outputs the audio to the **default audio output**.

> **Disclaimer:** QuietTinnitus is a hobby project and is **not a replacement
> for professional medical help**. It is not a diagnostic tool, does not
> treat any condition, and provides no medical advice. Tinnitus can have
> underlying causes that need professional attention — see a doctor or
> audiologist, especially for persistent, one-sided, or sudden tinnitus.
> Use this software **at your own risk**.

## How it works

Audio is routed through the program using a virtual audio cable for input:

1. System/app audio is sent to a **virtual input cable**
2. The Python program reads from it, applies a notch filter on the selected frequency range, and plays the result to the **default output device**

A second (output) virtual cable may be added later if we decide we need to route the filtered audio to other apps; not needed for now.

## Requirements

- Python 3
- A virtual audio cable for input (e.g. VB-Cable on Windows)
- Python audio libraries (e.g. `soundcard`, `scipy`)

## Layout

- `python/` — the Python program
- `python/settings.json` — notch frequency, notch Q, and audio source (created on first run)
- `requirements.txt` — Python dependencies

## How to use

1. Install a virtual audio cable (e.g. VB-Cable) and route the audio you want
   notched (e.g. Spotify) to the cable's playback endpoint (**CABLE Input**).
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Run the program:
   ```
   python python/main.py
   ```
4. Press **Ctrl+C** to stop.

### Finding your tinnitus frequency

`python python/find_frequency.py` runs a short self-administered pitch-matching
session (research basis: `docs/tinnitus-frequency-finder-plan.md`). It plays
tone bursts through your default output device; you adjust the frequency until
the tone's pitch matches your tinnitus (`+`/`-` to step, `s <hz>` to set,
`m` to mark a match). The median of five trials is offered for saving into
`settings.json` as the new notch frequency.

Hearing-safety limits are built in: capped volume, short bursts with gaps,
a 5-minute session cap, and a 250 Hz–8 kHz range (above 8 kHz, notched-sound
therapy showed little benefit in research). This is not a hearing test or a
diagnosis.

### First run

If `python/settings.json` does not exist yet, the program asks for:

- **Notch frequency in Hz** — your tinnitus frequency; blank keeps the default (4740)
- **Notch Q** — filter sharpness; blank keeps the default (60)

Your answers are saved to `settings.json`, along with the audio source
(default: `CABLE Output (VB-Audio Virtual Cable)`). If that device is not
available, a numbered menu of all input sources is shown and the choice is
saved too.

Later runs start immediately from the saved settings. To change the notch
frequency, Q, or source, edit `python/settings.json` (or delete it to be
asked again).

## Testing

Two test suites, both run from the repo root:

```
python python/test_main.py            # filter math, no audio hardware needed
python python/test_find_frequency.py  # frequency finder logic, no audio hardware needed
python python/test_live.py            # full path through the virtual cable
```

- **test_main.py** — synthetic signals only: the notch attenuates the target
  frequency by >30 dB, the passband (1000 Hz) is preserved within ±2%, and
  blockwise processing with carried filter state matches one-pass filtering
  exactly (no clicks at block boundaries).
- **test_live.py** — injects a short quiet test tone into the cable's playback
  endpoint, captures it from the configured audio source, and verifies the
  real pipeline attenuates the notch band while preserving the passband.
  Skips gracefully if the virtual cable is not installed. Note: it plays a
  few seconds of tone into the cable, so anything routed through it (e.g.
  Spotify) will hear it.
- **test_find_frequency.py** — clamping, frequency stepping, tone generation
  (shape, level cap, spectral peak) and median aggregation.

Latest results (2026-12, VB-Cable, 44.1 kHz):

```
PASS live test: 4740 Hz band attenuated (14231 -> 30), 1000 Hz preserved (14500 -> 14500)
PASS test_blockwise_processing_matches_single_pass
PASS test_notch_attenuates_target_frequency
PASS test_passband_frequency_is_preserved
3 tests passed
```

## Research sources

- [Listening to tailor-made notched music reduces tinnitus loudness and tinnitus-related auditory cortex activity](https://pubmed.ncbi.nlm.nih.gov/20080545/) — PNAS, 2010
- [Short and intense tailor-made notched music training against tinnitus: the tinnitus frequency matters](https://pubmed.ncbi.nlm.nih.gov/21935438/) — PLoS One, 2011
- [Efficacy of Tailor-Made Notched Music Training Versus Tinnitus Retraining Therapy in Adults With Chronic Subjective Tinnitus: A Randomized Controlled Clinical Trial](https://pubmed.ncbi.nlm.nih.gov/36534646/) — Ear and Hearing, 2023
- [Efficacy and safety of a modified sound therapy for patients with subjective tinnitus (MOST): a multicentre, double-blind, randomised controlled trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC12766481/) — EClinicalMedicine, 2025
- [The Role of Compliance and Cost in Regulating the Effectiveness of Notched Sound Therapy Phone Applications for Tinnitus Relief: Updated Analysis of a Prospective Randomized Control Trial](https://pubmed.ncbi.nlm.nih.gov/41199439/) — Otology & Neurotology, 2026
- [Tinnitus](https://www.nhs.uk/conditions/tinnitus/) — NHS info page
- [TinniQuiet (Official Site): Sound Therapy App for Tinnitus](https://tinniquiet.com/)

## License

MIT License

Copyright (c) 2025 Tinnitus Project

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.