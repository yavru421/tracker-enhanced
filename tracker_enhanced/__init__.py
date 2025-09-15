from . import core, phase1_enrich, phase2_visuals, phase3_hooks, phase4_integration, phase6_advanced

__all__ = [
  'core',
  'phase1_enrich',
  'phase2_visuals',
  'phase3_hooks',
  'phase4_integration',
  'phase6_advanced'
]

try:
  from importlib.resources import files as _files
  _version_path = _files(__package__).joinpath('..','VERSION')
except Exception:  # fallback
  from pathlib import Path as _P
  _version_path = _P(__file__).parent.parent / 'VERSION'

try:
  __version__ = _version_path.read_text().strip()
except Exception:
  __version__ = '0.0.0'
"""Enhanced GPS flight tracking package.

This package layers new functionality on top of the existing standalone
`gps_to_blender.py` workflow WITHOUT modifying original source files.

Phases implemented / scaffolded:
  - Phase 1: Data enrichment & metadata export
  - Phase 2: Visual differentiation (altitude gradient, waypoint markers)
  - Phase 3: (scaffold) Path refinement & VFX hooks
  - Phase 4: (scaffold) Camera / compositing integration
  - Phase 5: (scaffold) Blender add-on interface
  - Phase 6: (scaffold) Advanced multi-flight & terrain context

Import order keeps core small; higher phases may depend on lower ones.
"""

from .core import SRTParser, MP4MetadataExtractor, CoordinateConverter, GPSPoint

__all__ = [
    "SRTParser",
    "MP4MetadataExtractor",
    "CoordinateConverter",
    "GPSPoint",
]
