"""Core reusable logic extracted (non-invasive) from original script.

This mirrors the parsing & coordinate conversion behavior found in
`gps_to_blender.py` so that higher-phase modules can reuse functionality
without altering the original file.
"""
from __future__ import annotations

import re
import subprocess
import json
import math
from pathlib import Path
from typing import List, Tuple, Dict, Optional


class GPSPoint:
    def __init__(self, longitude: float, latitude: float, altitude: float, timestamp: float):
        self.longitude = longitude
        self.latitude = latitude
        self.altitude = altitude
        self.timestamp = timestamp  # seconds from start

    def __repr__(self) -> str:  # pragma: no cover (debug convenience)
        return (
            f"GPSPoint(lon={self.longitude:.6f}, lat={self.latitude:.6f}, "
            f"alt={self.altitude:.2f}, t={self.timestamp:.3f})"
        )


class SRTParser:
    def __init__(self, srt_file: str):
        self.srt_file = Path(srt_file)

    def parse(self) -> List[GPSPoint]:
        points: List[GPSPoint] = []
        text = self.srt_file.read_text(encoding="utf-8")
        blocks = text.strip().split("\n\n")
        for block in blocks:
            lines = block.strip().splitlines()
            if len(lines) < 3:
                continue
            timing_line = lines[1]
            ts = self._parse_timestamp(timing_line)
            for line in lines[2:]:
                m = re.search(r"GPS\(([^,]+),([^,]+),([^)]+)\)", line)
                if m:
                    try:
                        lon = float(m.group(1))
                        lat = float(m.group(2))
                        alt = float(m.group(3))
                        points.append(GPSPoint(lon, lat, alt, ts))
                    except ValueError:
                        continue
                    break
        return points

    def _parse_timestamp(self, timing_line: str) -> float:
        start = timing_line.split(" --> ")[0]
        hh, mm, rest = start.split(":")
        ss, ms = rest.split(",")
        return int(hh) * 3600 + int(mm) * 60 + int(ss) + int(ms) / 1000.0


class MP4MetadataExtractor:
    def __init__(self, mp4_file: str):
        self.mp4_file = Path(mp4_file)

    def extract_metadata(self) -> Dict:
        try:
            result = subprocess.run(
                ["exiftool", "-json", str(self.mp4_file)],
                capture_output=True,
                text=True,
                check=True,
            )
            data = json.loads(result.stdout)[0]
            return data
        except Exception:
            return {}

    def get_frame_rate(self, default: float = 24.0) -> float:
        md = self.extract_metadata()
        fr = md.get("VideoFrameRate")
        try:
            return float(fr) if fr else default
        except (ValueError, TypeError):
            return default


class CoordinateConverter:
    def __init__(self, gps_points: List[GPSPoint], scale_factor: float = 1000.0):
        self.gps_points = gps_points
        self.scale_factor = scale_factor
        self.origin = gps_points[0] if gps_points else None

    def to_blender_coordinates(self) -> List[Tuple[float, float, float, float]]:
        if not self.origin:
            return []
        out: List[Tuple[float, float, float, float]] = []
        base_lat_cos = math.cos(math.radians(self.origin.latitude))
        for p in self.gps_points:
            dlon = p.longitude - self.origin.longitude
            dlat = p.latitude - self.origin.latitude
            dalt = p.altitude - self.origin.altitude
            x = dlon * 111_320 * base_lat_cos
            y = dlat * 111_320
            z = dalt
            x *= self.scale_factor / 1000.0
            y *= self.scale_factor / 1000.0
            z *= self.scale_factor / 100.0
            out.append((x, y, z, p.timestamp))
        return out
