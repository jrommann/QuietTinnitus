# Tinnitus

A Python program for notched audio: it takes an audio source in, applies a filter to notch out a selected frequency range, and re-outputs the audio to the **default audio output**.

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

## Research sources

- https://pubmed.ncbi.nlm.nih.gov/20080545/
- https://pubmed.ncbi.nlm.nih.gov/21935438/
- https://pubmed.ncbi.nlm.nih.gov/36534646/
- https://pmc.ncbi.nlm.nih.gov/articles/PMC12766481/
- https://pubmed.ncbi.nlm.nih.gov/41199439/
- https://www.nhs.uk/conditions/tinnitus/