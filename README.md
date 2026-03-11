# Audacity Voice Cleanup Work Sample

A small, reproducible work sample showing practical audio cleanup in **Audacity**.

This repo includes:
- A noisy raw voice clip
- A cleaned reference output
- A short step-by-step Audacity workflow
- A script to compare your exported result with the reference
- A local browser UI for interactive comparison
- Direct Audacity automation via `mod-script-pipe`

## Repo Structure

```text
assets/
  raw/voice_noisy.wav
  reference/voice_clean_reference.wav
docs/
  audacity-steps.md
scripts/
  generate_demo_audio.py
  compare_audio.py
  audacity_pipe_client.py
  run_audacity_cleanup.py
ui/
  index.html
  styles.css
  app.js
```

## Local UI Demo

Run a local static server from the project root:

```bash
python3 -m http.server 8000
```

Then open:

`http://localhost:8000/ui/`

UI flow:
1. Upload your cleaned WAV export from Audacity.
2. Play raw/reference/your audio directly in the page.
3. Click `Compare With Reference` to get RMS/Peak metrics and pass/check status.

## Direct Audacity Integration (Open-Source Tool Usage)

This project can call **Audacity directly** (not just manual workflow docs) using Audacity's `mod-script-pipe`.

1. In Audacity, enable `mod-script-pipe`:
   - `Preferences -> Modules`
   - set `mod-script-pipe` to `Enabled`
   - restart Audacity
2. Run the automation script:

```bash
python3 scripts/run_audacity_cleanup.py --input assets/raw/voice_noisy.wav --output my_clean_from_audacity.wav
```

3. Validate output:

```bash
python3 scripts/compare_audio.py my_clean_from_audacity.wav
```

Integration details: [docs/direct-integration-use-case.md](docs/direct-integration-use-case.md)

## Quick Demo (Try It)

1. Open `assets/raw/voice_noisy.wav` in Audacity.
2. Follow [docs/audacity-steps.md](docs/audacity-steps.md).
3. Export your result as `my_clean.wav`.
4. Run:

```bash
python3 scripts/compare_audio.py my_clean.wav
```

You will get RMS/Peak metrics and a simple pass/check outcome.

## Skills Demonstrated

- Noise cleanup for speech
- Basic mastering chain (normalize, HPF, noise reduction, compression, limiting)
- Reproducible workflow with measurable output

## Regenerate Demo Assets

If needed, regenerate the bundled WAV files:

```bash
python3 scripts/generate_demo_audio.py
```

## Notes

- Small differences are expected across Audacity versions and manual tuning.
- This sample is intentionally short for fast reviewer validation.

## License

MIT (see [LICENSE](LICENSE)).
