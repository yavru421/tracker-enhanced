#!/usr/bin/env python3
"""
Comprehensive test automation for GPS tracking system.
Runs all test suites and generates reports.
"""
import subprocess
import sys
import json
import time
from pathlib import Path
from datetime import datetime


class TestAutomation:
    """Automate comprehensive testing of GPS tracking system."""

    def __init__(self, base_dir=None):
        self.base_dir = Path(base_dir) if base_dir else Path(__file__).parent.parent
        self.results = {
            'timestamp': datetime.now().isoformat(),
            'test_suites': {},
            'overall_status': 'UNKNOWN'
        }

    def run_command(self, cmd, description, timeout=300):
        """Run a command and capture results."""
        print(f"\n{'='*50}")
        print(f"Running: {description}")
        print(f"Command: {' '.join(cmd)}")
        print(f"{'='*50}")

        start_time = time.time()

        try:
            result = subprocess.run(
                cmd,
                cwd=self.base_dir,
                capture_output=True,
                text=True,
                timeout=timeout
            )

            duration = time.time() - start_time

            suite_result = {
                'success': result.returncode == 0,
                'duration': duration,
                'returncode': result.returncode,
                'stdout': result.stdout,
                'stderr': result.stderr,
                'command': ' '.join(cmd)
            }

            if result.returncode == 0:
                print(f"✅ {description}: PASSED ({duration:.2f}s)")
            else:
                print(f"❌ {description}: FAILED ({duration:.2f}s)")
                print(f"Error: {result.stderr}")

            return suite_result

        except subprocess.TimeoutExpired:
            duration = time.time() - start_time
            print(f"⏱️ {description}: TIMEOUT after {duration:.2f}s")
            return {
                'success': False,
                'duration': duration,
                'error': 'Timeout expired',
                'timeout': timeout,
                'command': ' '.join(cmd)
            }
        except Exception as e:
            duration = time.time() - start_time
            print(f"💥 {description}: ERROR - {e}")
            return {
                'success': False,
                'duration': duration,
                'error': str(e),
                'command': ' '.join(cmd)
            }

    def run_unit_tests(self):
        """Run pytest unit tests."""
        cmd = [
            sys.executable, "-m", "pytest",
            "tests/test_comprehensive.py",
            "--verbose",
            "--tb=short",
            "--cov=tracker_enhanced",
            "--cov-report=html:htmlcov",
            "--cov-report=term-missing",
            "--html=test_report.html",
            "--self-contained-html"
        ]

        result = self.run_command(cmd, "Unit Tests (pytest)")
        self.results['test_suites']['unit_tests'] = result
        return result

    def run_performance_tests(self):
        """Run performance benchmarks."""
        cmd = [
            sys.executable,
            "tests/test_performance.py",
            "DJI_0010.SRT"
        ]

        result = self.run_command(cmd, "Performance Benchmarks")
        self.results['test_suites']['performance_tests'] = result
        return result

    def run_blender_integration_tests(self):
        """Run Blender integration tests."""
        cmd = [
            sys.executable,
            "tests/test_blender_integration.py",
            "DJI_0010.SRT"
        ]

        result = self.run_command(cmd, "Blender Integration Tests", timeout=600)  # 10 min timeout
        self.results['test_suites']['blender_integration'] = result
        return result

    def test_enhanced_workflow(self):
        """Test the enhanced workflow end-to-end."""
        cmd = [
            sys.executable,
            "generate_enhanced_flight.py",
            "--srt", "DJI_0010.SRT",
            "--mp4", "DJI_0010.MP4",
            "--output", "test_flight_enhanced.py",
            "--markers",
            "--camera",
            "--csv"
        ]

        result = self.run_command(cmd, "Enhanced Workflow End-to-End Test")
        self.results['test_suites']['enhanced_workflow'] = result
        return result

    def validate_generated_files(self):
        """Validate that all expected files were generated."""
        expected_files = [
            "test_flight_enhanced.py",
            "test_flight_enhanced_meta.json",
            "test_flight_enhanced_markers.py",
            "test_flight_enhanced_camera.py",
            "test_flight_enhanced.csv"
        ]

        validation_results = {
            'success': True,
            'files_checked': len(expected_files),
            'files_found': 0,
            'missing_files': [],
            'file_sizes': {}
        }

        for file_name in expected_files:
            file_path = self.base_dir / file_name
            if file_path.exists():
                validation_results['files_found'] += 1
                validation_results['file_sizes'][file_name] = file_path.stat().st_size
            else:
                validation_results['missing_files'].append(file_name)
                validation_results['success'] = False

        if validation_results['success']:
            print(f"✅ File Generation Validation: PASSED ({validation_results['files_found']}/{validation_results['files_checked']} files)")
        else:
            print(f"❌ File Generation Validation: FAILED (missing: {validation_results['missing_files']})")

        self.results['test_suites']['file_validation'] = validation_results
        return validation_results

    def run_code_quality_checks(self):
        """Run code quality checks (linting, formatting)."""
        # Try to run flake8 if available
        try:
            cmd = [sys.executable, "-m", "flake8", "tracker_enhanced/", "--max-line-length=120"]
            result = self.run_command(cmd, "Code Quality (flake8)")
            self.results['test_suites']['code_quality'] = result
            return result
        except:
            print("⚠️ Code Quality: Skipped (flake8 not available)")
            return {'success': True, 'skipped': True, 'reason': 'flake8 not available'}

    def generate_test_summary(self):
        """Generate comprehensive test summary."""
        print(f"\n{'='*60}")
        print("COMPREHENSIVE TEST SUMMARY")
        print(f"{'='*60}")

        total_suites = len(self.results['test_suites'])
        passed_suites = sum(1 for suite in self.results['test_suites'].values()
                          if suite.get('success', False))

        self.results['summary'] = {
            'total_test_suites': total_suites,
            'passed_test_suites': passed_suites,
            'failed_test_suites': total_suites - passed_suites,
            'success_rate': passed_suites / total_suites if total_suites > 0 else 0,
            'total_duration': sum(suite.get('duration', 0) for suite in self.results['test_suites'].values())
        }

        # Determine overall status
        if passed_suites == total_suites:
            self.results['overall_status'] = 'PASSED'
            status_icon = "✅"
        elif passed_suites > 0:
            self.results['overall_status'] = 'PARTIAL'
            status_icon = "⚠️"
        else:
            self.results['overall_status'] = 'FAILED'
            status_icon = "❌"

        summary = self.results['summary']

        print(f"\nTest Results Summary:")
        print(f"  Total Test Suites: {summary['total_test_suites']}")
        print(f"  Passed: {summary['passed_test_suites']}")
        print(f"  Failed: {summary['failed_test_suites']}")
        print(f"  Success Rate: {summary['success_rate']:.1%}")
        print(f"  Total Duration: {summary['total_duration']:.2f}s")
        print(f"  Overall Status: {status_icon} {self.results['overall_status']}")

        # Detailed breakdown
        print(f"\nDetailed Results:")
        for suite_name, suite_result in self.results['test_suites'].items():
            status = "✅ PASSED" if suite_result.get('success', False) else "❌ FAILED"
            duration = suite_result.get('duration', 0)
            print(f"  {suite_name}: {status} ({duration:.2f}s)")

        return self.results['summary']

    def save_results(self, output_file="comprehensive_test_results.json"):
        """Save detailed test results to JSON."""
        results_path = self.base_dir / output_file
        with open(results_path, 'w') as f:
            json.dump(self.results, f, indent=2)

        print(f"\nDetailed results saved to: {results_path}")
        return results_path

    def run_all_tests(self):
        """Run comprehensive test suite."""
        print("🚀 Starting Comprehensive GPS Tracking System Tests")
        print(f"Base Directory: {self.base_dir}")
        print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        test_sequence = [
            ("Unit Tests", self.run_unit_tests),
            ("Enhanced Workflow", self.test_enhanced_workflow),
            ("File Validation", self.validate_generated_files),
            ("Performance Tests", self.run_performance_tests),
            ("Code Quality", self.run_code_quality_checks),
            ("Blender Integration", self.run_blender_integration_tests),
        ]

        for test_name, test_func in test_sequence:
            try:
                test_func()
            except Exception as e:
                print(f"💥 {test_name}: CRITICAL ERROR - {e}")
                self.results['test_suites'][test_name.lower().replace(' ', '_')] = {
                    'success': False,
                    'error': str(e),
                    'critical_error': True
                }

        # Generate summary and save results
        self.generate_test_summary()
        self.save_results()

        return self.results


def main():
    """Main entry point for test automation."""
    automation = TestAutomation()
    results = automation.run_all_tests()

    # Exit with appropriate code
    if results['overall_status'] == 'PASSED':
        sys.exit(0)
    elif results['overall_status'] == 'PARTIAL':
        sys.exit(1)
    else:
        sys.exit(2)


if __name__ == "__main__":
    main()
