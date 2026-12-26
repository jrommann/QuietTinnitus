# Plan: Tinnitus Frequency Finder

A companion app to QuietTinnitus that identifies the user's tinnitus
frequency, so the notch filter can be centered on it ("tailor-made" notching).

## Why this app (from the research)

- **PNAS 2010** ([20080545](https://pubmed.ncbi.nlm.nih.gov/20080545/)): notched
  music tailored to the *individual's* tinnitus frequency reduced tinnitus
  loudness and tinnitus-related auditory cortex activity. The whole therapy
  depends on knowing that frequency — this app finds it.
- **PLoS One 2011** ([21935438](https://pubmed.ncbi.nlm.nih.gov/21935438/)):
  "the tinnitus frequency matters." Effects were significant for tinnitus
  frequencies ≤ 8 kHz but **not** for > 8 kHz. The app must therefore work
  reliably below 8 kHz and warn when a matched frequency falls outside the
  range where the therapy showed benefit.
- **Ear & Hearing 2023** ([36534646](https://pubmed.ncbi.nlm.nih.gov/36534646/)):
  TMNMT beat tinnitus retraining therapy and is noted as having a *simpler
  process and higher compliance*. The matching procedure must stay simple —
  a few minutes, no audiologist training required.
- **EClinicalMedicine 2025** ([PMC12766481](https://pmc.ncbi.nlm.nih.gov/articles/PMC12766481/)):
  the MOST trial used frequency-customised sound daily for up to 9 months with
  improvement over time. Implication: the matched frequency may shift over
  months — support easy re-matching, and consider storing match history.
- **Otology & Neurotology 2026** ([41199439](https://pubmed.ncbi.nlm.nih.gov/41199439/)):
  reduced cost increased uptake (2.2×); compliance itself was not the driver —
  perceived empowerment was. Implication: keep the app free, local, and
  low-friction; don't invest in gamification or accounts.
- **NHS** ([tinnitus info](https://www.nhs.uk/conditions/tinnitus/)): tinnitus
  is common and often described as ringing/buzzing; pitch matching is normally
  an audiologist procedure — this app is a self-administered version and is
  **not** a diagnostic or hearing-test tool. The app must say so.

## Matching method

Standard pitch-matching principle, simplified for self-use:

1. User starts a quiet session in a quiet room.
2. The app plays a pure tone through the **default output device** (no virtual
   cable needed for matching).
3. **Method of adjustment**: the user moves the tone frequency up/down
   (keyboard keys or typed value) until its pitch matches the pitch of their
   tinnitus percept, then marks the match.
4. Repeat for several trials (e.g. 5), starting from different frequencies so
   the user isn't anchored to the first guess.
5. Aggregate: report the median of the trial matches; discard obvious outliers.

## Design

- New script: `python/find_frequency.py` (CLI, same stack as the main app:
  `soundcard` for playback, `numpy` for tone generation).
- Writes the agreed frequency into `python/settings.json` (`notch_freq_hz`)
  after showing it and asking for confirmation — the notch app picks it up on
  next run.
- Pure functions (tone generation, trial aggregation) kept separate and
  unit-tested, following the `main.py` testability pattern.

### Hearing-safety limits (non-negotiable)

- Tone level capped at ~50% of output, user warned before starting.
- Short tones with gaps, not continuous exposure; session capped at ~5 min.
- Frequencies limited to a safe, useful range (250 Hz – 8 kHz), with the
  >8 kHz research caveat surfaced to the user.
- Clear disclaimer: self-match, not a medical diagnosis; see an audiologist
  for persistent or one-sided tinnitus.

## Out of scope (MVP)

- GUI (CLI only for now)
- Loudness matching / mini-masking
- Audiometric hearing tests
- Accounts, cloud, gamification (research says these don't drive outcomes)

## Milestones

1. **Prototype** — tone playback + keyboard adjustment + single match saved
   to settings.json.
2. **Robustness** — multi-trial flow, median aggregation, 8 kHz range warning,
   safety limits.
3. **Integration** — confirmation step writing to settings.json, README
   "How to use" section, unit tests for the pure logic.
4. *(Later, optional)* — match history for drift re-checks (per MOST trial),
   simple GUI, guided re-matching reminders.