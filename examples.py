#!/usr/bin/env python3
"""
Example usage scripts for GPS to Blender Animation Tool

This file shows different ways to use the gps_to_blender.py tool
with various parameters and configurations.
"""

import subprocess
import sys
from pathlib import Path

def run_command(cmd):
    """Run a command and print the result."""
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print("Errors:", result.stderr)
    print("-" * 50)

def main():
    # Check if files exist
    srt_file = "DJI_0010.SRT"
    mp4_file = "DJI_0010.MP4"

    if not Path(srt_file).exists():
        print(f"Error: {srt_file} not found")
        return

    if not Path(mp4_file).exists():
        print(f"Error: {mp4_file} not found")
        return

    print("GPS to Blender Animation Tool - Example Usage")
    print("=" * 60)

    # Example 1: Basic usage
    print("Example 1: Basic conversion")
    run_command([
        "python", "gps_to_blender.py",
        "--srt", srt_file,
        "--mp4", mp4_file,
        "--output", "basic_flight.py"
    ])

    # Example 2: Smaller scale for close-up view
    print("Example 2: Smaller scale (close-up view)")
    run_command([
        "python", "gps_to_blender.py",
        "--srt", srt_file,
        "--mp4", mp4_file,
        "--output", "close_up_flight.py",
        "--scale", "500"
    ])

    # Example 3: Larger scale for overview
    print("Example 3: Larger scale (overview)")
    run_command([
        "python", "gps_to_blender.py",
        "--srt", srt_file,
        "--mp4", mp4_file,
        "--output", "overview_flight.py",
        "--scale", "2000"
    ])

    # Example 4: Different frame rate
    print("Example 4: Custom frame rate")
    run_command([
        "python", "gps_to_blender.py",
        "--srt", srt_file,
        "--mp4", mp4_file,
        "--output", "smooth_flight.py",
        "--fps", "60"
    ])

    # Example 5: Very detailed/precise scaling
    print("Example 5: High precision (very small scale)")
    run_command([
        "python", "gps_to_blender.py",
        "--srt", srt_file,
        "--mp4", mp4_file,
        "--output", "precise_flight.py",
        "--scale", "100"
    ])

    print("All examples completed!")
    print("\nGenerated files:")
    for script in ["basic_flight.py", "close_up_flight.py", "overview_flight.py",
                   "smooth_flight.py", "precise_flight.py"]:
        if Path(script).exists():
            print(f"  ✓ {script}")
        else:
            print(f"  ✗ {script} (failed to generate)")

    print("\nTip: Try different scripts in Blender to see which scale works best for your project!")

if __name__ == "__main__":
    main()
