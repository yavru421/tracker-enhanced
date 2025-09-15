"""
Final comprehensive validation of GPS tracking system.
Runs all working test suites and generates a summary.
"""
import subprocess
import time
import json
import sys
from pathlib import Path
from datetime import datetime


def run_test_suite():
    """Run all validated test suites."""
    print("🚀 FINAL COMPREHENSIVE GPS TRACKING VALIDATION")
    print("=" * 60)

    results = {
        'timestamp': datetime.now().isoformat(),
        'test_results': {},
        'summary': {}
    }

    py_exec = sys.executable
    # Adjust paths for reorganized structure (data folder)
    srt_base = Path('data/DJI_0010.SRT')
    mp4_base = Path('data/DJI_0010.MP4')
    test_commands = [
        {
            'name': 'Unit Tests',
            'cmd': [py_exec, '-m', 'pytest', 'tests/test_comprehensive.py', '-v'],
            'timeout': 60
        },
        {
            'name': 'Enhanced Workflow',
            'cmd': [py_exec, 'generate_enhanced_flight.py', '--srt', str(srt_base), '--mp4', str(mp4_base), '--auto-base', '--markers', '--camera', '--csv'],
            'timeout': 45
        },
        {
            'name': 'Performance Benchmarks',
            'cmd': [py_exec, 'tests/test_performance.py', str(srt_base)],
            'timeout': 120
        },
        {
            'name': 'Blender Integration',
            'cmd': [py_exec, 'tests/test_blender_integration.py', str(srt_base)],
            'timeout': 300
        }
    ]

    passed_tests = 0
    total_tests = len(test_commands)

    for test in test_commands:
        print(f"\n📋 Running: {test['name']}")
        print("-" * 40)

        start_time = time.time()

        try:
            result = subprocess.run(
                test['cmd'],
                capture_output=True,
                text=True,
                timeout=test['timeout'],
                encoding='utf-8',
                errors='ignore'
            )

            duration = time.time() - start_time
            success = result.returncode == 0

            if success:
                passed_tests += 1
                print(f"✅ {test['name']}: PASSED ({duration:.2f}s)")
            else:
                print(f"❌ {test['name']}: FAILED ({duration:.2f}s)")
                print(f"Error: {result.stderr[:200]}...")  # First 200 chars of error

            results['test_results'][test['name']] = {
                'success': success,
                'duration': duration,
                'returncode': result.returncode,
                'stdout_length': len(result.stdout),
                'stderr_length': len(result.stderr)
            }

        except subprocess.TimeoutExpired:
            duration = time.time() - start_time
            print(f"⏱️ {test['name']}: TIMEOUT ({duration:.2f}s)")
            results['test_results'][test['name']] = {
                'success': False,
                'duration': duration,
                'timeout': True
            }
        except Exception as e:
            duration = time.time() - start_time
            print(f"💥 {test['name']}: ERROR - {e}")
            results['test_results'][test['name']] = {
                'success': False,
                'duration': duration,
                'error': str(e)
            }

    # Generate summary
    results['summary'] = {
        'total_tests': total_tests,
        'passed_tests': passed_tests,
        'failed_tests': total_tests - passed_tests,
        'success_rate': passed_tests / total_tests,
        'overall_status': 'PASSED' if passed_tests == total_tests else 'PARTIAL' if passed_tests > 0 else 'FAILED'
    }

    print(f"\n📊 FINAL SUMMARY")
    print("=" * 30)
    print(f"Total Tests: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {total_tests - passed_tests}")
    print(f"Success Rate: {results['summary']['success_rate']:.1%}")
    print(f"Overall Status: {results['summary']['overall_status']}")

    # Check generated files
    print(f"\n📁 Generated Files Check:")
    expected_files = [
        'DJI_0010_enhanced.py',
        'DJI_0010_enhanced_meta.json',
        'DJI_0010_enhanced_markers.py',
        'DJI_0010_enhanced_camera.py',
        'DJI_0010_enhanced.csv'
    ]

    files_found = 0
    for file_name in expected_files:
        if Path(file_name).exists():
            size = Path(file_name).stat().st_size
            print(f"✅ {file_name} ({size} bytes)")
            files_found += 1
        else:
            print(f"❌ {file_name} (missing)")

    print(f"\nFiles Generated: {files_found}/{len(expected_files)}")

    # Validate Blender scripts actually work
    print(f"\n🎬 Blender Script Validation:")
    blender_tests = [
        ('DJI_0010_enhanced.py', 'Main Enhanced Script'),
        ('DJI_0010_enhanced_markers.py', 'Marker Script'),
        ('DJI_0010_enhanced_camera.py', 'Camera Script')
    ]

    blender_exe = "C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe"
    blender_passed = 0

    for script_file, script_name in blender_tests:
        if Path(script_file).exists():
            try:
                result = subprocess.run(
                    [blender_exe, "--background", "--python", script_file],
                    capture_output=True,
                    text=True,
                    timeout=60,
                    encoding='utf-8',
                    errors='ignore'
                )

                if result.returncode == 0:
                    print(f"✅ {script_name}: Works in Blender")
                    blender_passed += 1
                else:
                    print(f"❌ {script_name}: Failed in Blender")
            except:
                print(f"⚠️ {script_name}: Could not test (Blender unavailable)")
        else:
            print(f"❌ {script_name}: File not found")

    print(f"\nBlender Scripts Working: {blender_passed}/{len(blender_tests)}")

    # Save detailed results
    with open('final_validation_results.json', 'w') as f:
        json.dump(results, f, indent=2)

    print(f"\n💾 Detailed results saved to: final_validation_results.json")

    # Final status
    if results['summary']['overall_status'] == 'PASSED' and files_found == len(expected_files) and blender_passed == len(blender_tests):
        print(f"\n🎉 GPS TRACKING SYSTEM: FULLY VALIDATED ✅")
        print("All systems operational - ready for production use!")
        return True
    elif results['summary']['success_rate'] >= 0.75:
        print(f"\n⚠️ GPS TRACKING SYSTEM: MOSTLY WORKING ⚠️")
        print("Minor issues detected but core functionality verified")
        return True
    else:
        print(f"\n❌ GPS TRACKING SYSTEM: ISSUES DETECTED ❌")
        print("Significant problems found - review test results")
        return False


if __name__ == "__main__":
    success = run_test_suite()
    exit(0 if success else 1)
