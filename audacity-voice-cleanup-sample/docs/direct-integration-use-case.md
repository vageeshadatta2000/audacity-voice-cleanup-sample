# Direct Open-Source Tool Integration Use Case

## Product Concept

**Audacity QA Companion**: a lightweight validation app for audio editors.

- Editor does cleanup in Audacity.
- Companion app verifies output quality against a reference baseline.
- Optional automation mode runs cleanup commands directly in Audacity using `mod-script-pipe`.

## Why This Satisfies The Requirement

This project now uses Audacity directly through Audacity's own scripting interface:
- `scripts/audacity_pipe_client.py` sends commands to a live Audacity process.
- `scripts/run_audacity_cleanup.py` executes an Audacity cleanup chain (import, normalize, filter, compress, limit, export).

So this is not just "Audacity-inspired". It triggers actual Audacity functions at runtime.

## Demo Script

1. Start Audacity.
2. Enable `mod-script-pipe` in Audacity:
   - `Preferences -> Modules`
   - Set `mod-script-pipe` to `Enabled`
   - Restart Audacity.
3. Run:

```bash
python3 scripts/run_audacity_cleanup.py --input assets/raw/voice_noisy.wav --output my_clean_from_audacity.wav
```

4. Compare output:

```bash
python3 scripts/compare_audio.py my_clean_from_audacity.wav
```

## Submission Language (for the survey)

"I built an Audacity-integrated QA companion app. The app uses Audacity's open-source scripting module (`mod-script-pipe`) to run a real cleanup chain inside Audacity, exports processed audio, and validates output quality with reproducible metrics in a local web UI."
