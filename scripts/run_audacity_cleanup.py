#!/usr/bin/env python3
"""Run a direct cleanup workflow inside Audacity via mod-script-pipe.

This proves direct usage of open-source Audacity functionality.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from audacity_pipe_client import AudacityPipeClient, AudacityPipeError


def run_cleanup(client: AudacityPipeClient, input_wav: Path, output_wav: Path) -> None:
    cmds = [
        # Prevent stacked prior runs from affecting exports.
        "SelectTracks: Track=0 TrackCount=200 Mode=Set",
        "SetTrackAudio: Mute=True Solo=False",
        f'Import2: Filename="{input_wav.resolve()}"',
        "SetProject: Rate=16000",
        "SelectAll:",
        "Normalize: PeakLevel=-1 ApplyVolume=1 RemoveDcOffset=1 StereoIndependent=0",
        # Audacity 3.7.x command id uses a dash and enum rolloff values.
        "High-passFilter: FREQUENCY=100 ROLLOFF=dB12",
        "Compressor: thresholdDb=-18 makeupGainDb=0 kneeWidthDb=5 compressionRatio=3 lookaheadMs=1 attackMs=200 releaseMs=1000",
        "Limiter: thresholdDb=-3 makeupTargetDb=-1 kneeWidthDb=2 lookaheadMs=1 releaseMs=20",
        "Normalize: PeakLevel=-1 ApplyVolume=1 RemoveDcOffset=0 StereoIndependent=0",
        f'Export2: Filename="{output_wav.resolve()}" NumChannels=1',
    ]

    for cmd in cmds:
        print(f"-> {cmd}")
        response = client.send(cmd)
        if response:
            print(response)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Send a cleanup chain to a running Audacity session."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "assets" / "raw" / "voice_noisy.wav",
        help="Input WAV file",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "assets" / "reference" / "voice_clean_from_audacity.wav",
        help="Output WAV file",
    )
    parser.add_argument(
        "--list-commands",
        action="store_true",
        help="Print available Audacity command names from current session",
    )
    args = parser.parse_args()

    client = AudacityPipeClient()
    try:
        if args.list_commands:
            print(client.send("GetInfo: Type=Commands"))
            return 0

        run_cleanup(client, args.input, args.output)
        print(f"\nDone. Output should be at: {args.output.resolve()}")
        return 0
    except AudacityPipeError as exc:
        print(exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
