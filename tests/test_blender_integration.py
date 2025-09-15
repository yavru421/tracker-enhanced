"""
Blender integration tests - validate scripts actually work in Blender.
"""
import subprocess
import tempfile
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from tracker_enhanced.core import SRTParser, CoordinateConverter
from tracker_enhanced.phase1_enrich import compute_enriched_metrics, generate_enriched_blender_script
from tracker_enhanced.phase2_visuals import generate_waypoint_marker_script
from tracker_enhanced.phase4_integration import generate_camera_follow_script


class BlenderValidator:
    """Validate that generated scripts work in Blender."""

    def __init__(self, blender_executable=None):
        self.blender_exe = blender_executable or "C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe"

    def validate_script_syntax(self, script_path: str):
        """Check if script has valid Python syntax."""
        try:
            with open(script_path, 'r') as f:
                script_content = f.read()

            # Try to compile as Python code
            compile(script_content, script_path, 'exec')
            return True, "Syntax valid"
        except SyntaxError as e:
            return False, f"Syntax error: {e}"
        except Exception as e:
            return False, f"Error: {e}"

    def run_script_in_blender(self, script_path: str, timeout=60):
        """Run script in Blender and capture output."""
        try:
            cmd = [
                self.blender_exe,
                "--background",
                "--python", script_path
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
                encoding='utf-8',
                errors='ignore'  # Ignore unicode errors
            )

            return {
                'success': result.returncode == 0,
                'returncode': result.returncode,
                'stdout': result.stdout or "",
                'stderr': result.stderr or ""
            }

        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'error': 'Timeout expired',
                'timeout': timeout
            }
        except FileNotFoundError:
            return {
                'success': False,
                'error': f'Blender executable not found: {self.blender_exe}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def validate_enhanced_script(self, srt_file: str):
        """Create and validate enhanced flight script."""
        # Parse SRT
        parser = SRTParser(srt_file)
        gps_points = parser.parse()

        if not gps_points:
            return {'success': False, 'error': 'No GPS points parsed'}

        # Convert coordinates
        converter = CoordinateConverter(gps_points, scale_factor=1000.0)
        blender_coords = converter.to_blender_coordinates()

        # Compute metrics
        metrics = compute_enriched_metrics(blender_coords)

        # Generate script
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            generate_enriched_blender_script(blender_coords, metrics, f.name, 24.0)
            script_path = f.name

        # Validate syntax
        syntax_valid, syntax_msg = self.validate_script_syntax(script_path)
        if not syntax_valid:
            return {'success': False, 'error': f'Syntax validation failed: {syntax_msg}'}

        # Run in Blender
        result = self.run_script_in_blender(script_path)

        # Check for success indicators in output
        if result['success']:
            stdout = result['stdout']
            success_indicators = [
                'Enriched flight path created',
                'Points:',
                'Duration',
                'Avg speed',
                'Max:'
            ]

            success_count = sum(1 for indicator in success_indicators if indicator in stdout)
            result['validation_score'] = success_count / len(success_indicators)
            result['success_indicators_found'] = success_count
            result['total_indicators'] = len(success_indicators)

        # Cleanup
        Path(script_path).unlink()

        return result

    def validate_marker_script(self, srt_file: str):
        """Validate marker augmentation script."""
        # Parse and convert
        parser = SRTParser(srt_file)
        gps_points = parser.parse()
        converter = CoordinateConverter(gps_points, scale_factor=1000.0)
        blender_coords = converter.to_blender_coordinates()

        # Create base script
        metrics = compute_enriched_metrics(blender_coords)
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as base_f:
            generate_enriched_blender_script(blender_coords, metrics, base_f.name, 24.0)
            base_script = base_f.name

        # Create marker script
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as marker_f:
            generate_waypoint_marker_script(blender_coords, marker_f.name)
            marker_script = marker_f.name

        # Run both scripts
        result = self.run_script_in_blender_multiple([base_script, marker_script])

        # Check for marker-specific output
        if result['success']:
            stdout = result['stdout']
            marker_indicators = [
                'Waypoint markers added',
                'StartMarker',
                'EndMarker',
                'MaxAlt'
            ]

            marker_count = sum(1 for indicator in marker_indicators if indicator in stdout)
            result['marker_validation_score'] = marker_count / len(marker_indicators)

        # Cleanup
        Path(base_script).unlink()
        Path(marker_script).unlink()

        return result

    def run_script_in_blender_multiple(self, script_paths: list, timeout=60):
        """Run multiple scripts in Blender sequentially."""
        try:
            cmd = [self.blender_exe, "--background"]
            for script_path in script_paths:
                cmd.extend(["--python", script_path])

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
                encoding='utf-8',
                errors='ignore'  # Ignore unicode errors
            )

            return {
                'success': result.returncode == 0,
                'returncode': result.returncode,
                'stdout': result.stdout or "",
                'stderr': result.stderr or "",
                'scripts_count': len(script_paths)
            }

        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'error': 'Timeout expired',
                'timeout': timeout
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def validate_camera_script(self, srt_file: str):
        """Validate camera follow script."""
        # Parse and convert
        parser = SRTParser(srt_file)
        gps_points = parser.parse()
        converter = CoordinateConverter(gps_points, scale_factor=1000.0)
        blender_coords = converter.to_blender_coordinates()

        # Create base script
        metrics = compute_enriched_metrics(blender_coords)
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as base_f:
            generate_enriched_blender_script(blender_coords, metrics, base_f.name, 24.0)
            base_script = base_f.name

        # Create camera script
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as camera_f:
            generate_camera_follow_script(blender_coords, camera_f.name)
            camera_script = camera_f.name

        # Run both scripts
        result = self.run_script_in_blender_multiple([base_script, camera_script])

        # Check for camera-specific output
        if result['success']:
            stdout = result['stdout']
            camera_indicators = [
                'Camera follow setup complete',
                'TRACK_TO',
                'Phase 4'
            ]

            camera_count = sum(1 for indicator in camera_indicators if indicator in stdout)
            result['camera_validation_score'] = camera_count / len(camera_indicators)

        # Cleanup
        Path(base_script).unlink()
        Path(camera_script).unlink()

        return result

    def comprehensive_validation(self, srt_file: str):
        """Run comprehensive validation of all script types."""
        results = {
            'srt_file': srt_file,
            'timestamp': str(Path(__file__).stat().st_mtime),
            'blender_executable': self.blender_exe
        }

        print(f"Validating scripts with {srt_file}...")

        # Validate enhanced script
        print("  Testing enhanced script...")
        enhanced_result = self.validate_enhanced_script(srt_file)
        results['enhanced_script'] = enhanced_result

        if enhanced_result['success']:
            print(f"    ✅ Enhanced script validation: PASSED (score: {enhanced_result.get('validation_score', 0):.2f})")
        else:
            print(f"    ❌ Enhanced script validation: FAILED - {enhanced_result.get('error', 'Unknown error')}")

        # Validate marker script
        print("  Testing marker script...")
        marker_result = self.validate_marker_script(srt_file)
        results['marker_script'] = marker_result

        if marker_result['success']:
            print(f"    ✅ Marker script validation: PASSED (score: {marker_result.get('marker_validation_score', 0):.2f})")
        else:
            print(f"    ❌ Marker script validation: FAILED - {marker_result.get('error', 'Unknown error')}")

        # Validate camera script
        print("  Testing camera script...")
        camera_result = self.validate_camera_script(srt_file)
        results['camera_script'] = camera_result

        if camera_result['success']:
            print(f"    ✅ Camera script validation: PASSED (score: {camera_result.get('camera_validation_score', 0):.2f})")
        else:
            print(f"    ❌ Camera script validation: FAILED - {camera_result.get('error', 'Unknown error')}")

        # Overall assessment
        success_count = sum(1 for key in ['enhanced_script', 'marker_script', 'camera_script']
                          if results[key]['success'])

        results['overall_success'] = success_count == 3
        results['success_rate'] = success_count / 3

        print(f"\nOverall validation: {success_count}/3 passed ({results['success_rate']:.1%})")

        return results


from typing import Optional

def run_blender_validation(srt_file: str = "DJI_0010.SRT", blender_exe: Optional[str] = None):
    """Run comprehensive Blender validation."""
    print("=" * 60)
    print("BLENDER INTEGRATION VALIDATION")
    print("=" * 60)

    validator = BlenderValidator(blender_exe)
    results = validator.comprehensive_validation(srt_file)

    # Save results
    results_file = "blender_validation_results.json"
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)

    print(f"\nDetailed results saved to: {results_file}")

    return results


if __name__ == "__main__":
    import sys
    srt_file = sys.argv[1] if len(sys.argv) > 1 else "DJI_0010.SRT"
    blender_exe = sys.argv[2] if len(sys.argv) > 2 else None

    run_blender_validation(srt_file, blender_exe)
