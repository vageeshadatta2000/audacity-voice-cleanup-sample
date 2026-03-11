# Audacity Workflow (2-5 minutes)

Use these settings to produce `my_clean.wav` from `assets/raw/voice_noisy.wav`.

1. Open Audacity and import `assets/raw/voice_noisy.wav`.
2. Select all (`Cmd+A` / `Ctrl+A`).
3. Apply `Normalize`:
   - Remove DC offset: Enabled
   - Normalize peak amplitude: `-1.0 dB`
4. Apply `High-Pass Filter`:
   - Cutoff frequency: `100 Hz`
   - Rolloff: `12 dB per octave`
5. Apply `Noise Reduction`:
   - First, select a quiet region and click `Get Noise Profile`
   - Then select all and apply:
   - Noise reduction: `10 dB`
   - Sensitivity: `6.00`
   - Frequency smoothing: `3 bands`
6. Apply `Compressor`:
   - Threshold: `-18 dB`
   - Noise floor: `-40 dB`
   - Ratio: `3:1`
   - Attack time: `0.20 s`
   - Release time: `1.0 s`
   - Make-up gain for 0 dB after compressing: Enabled
7. Apply `Limiter` (optional but recommended):
   - Type: `Soft Limit`
   - Input gain: `0 dB`
   - Limit to: `-1 dB`
8. Export as mono WAV named `my_clean.wav`.

Compare your file with:

```bash
python3 scripts/compare_audio.py my_clean.wav
```
