"""
Performance benchmarks and validation tests for GPS tracking system.
"""
import time
import memory_profiler
import cProfile
import pstats
from pathlib import Path
import sys
import json
import statistics
import math

sys.path.insert(0, str(Path(__file__).parent.parent))

from tracker_enhanced.core import SRTParser, CoordinateConverter
from tracker_enhanced.phase1_enrich import compute_enriched_metrics


class PerformanceBenchmark:
    """Benchmark performance of GPS tracking operations."""

    def __init__(self):
        self.results = {}

    def benchmark_srt_parsing(self, srt_file: str, runs: int = 5):
        """Benchmark SRT file parsing performance."""
        parser = SRTParser(srt_file)
        times = []
        points = []

        for _ in range(runs):
            start_time = time.time()
            points = parser.parse()
            end_time = time.time()
            times.append(end_time - start_time)

        self.results['srt_parsing'] = {
            'points_count': len(points),
            'avg_time': statistics.mean(times),
            'min_time': min(times),
            'max_time': max(times),
            'std_dev': statistics.stdev(times) if len(times) > 1 else 0,
        }

        print(f"SRT Parsing Performance:")
        print(f"  Points parsed: {len(points)}")
        print(f"  Average time: {statistics.mean(times):.4f}s")
        print(f"  Min/Max time: {min(times):.4f}s / {max(times):.4f}s")
        return points

    def benchmark_coordinate_conversion(self, gps_points, runs: int = 5):
        """Benchmark coordinate conversion performance."""
        converter = CoordinateConverter(gps_points, scale_factor=1000.0)
        times = []
        blender_coords = []

        for _ in range(runs):
            start_time = time.time()
            blender_coords = converter.to_blender_coordinates()
            end_time = time.time()
            times.append(end_time - start_time)

        self.results['coordinate_conversion'] = {
            'points_count': len(blender_coords),
            'avg_time': statistics.mean(times),
            'min_time': min(times),
            'max_time': max(times),
            'std_dev': statistics.stdev(times) if len(times) > 1 else 0,
        }

        print(f"\nCoordinate Conversion Performance:")
        print(f"  Points converted: {len(blender_coords)}")
        print(f"  Average time: {statistics.mean(times):.4f}s")
        print(f"  Min/Max time: {min(times):.4f}s / {max(times):.4f}s")
        return blender_coords

    def benchmark_enrichment(self, blender_coords, runs: int = 5):
        """Benchmark data enrichment performance."""
        times = []
        metrics = {}

        for _ in range(runs):
            start_time = time.time()
            metrics = compute_enriched_metrics(blender_coords)
            end_time = time.time()
            times.append(end_time - start_time)

        self.results['enrichment'] = {
            'points_count': len(blender_coords),
            'avg_time': statistics.mean(times),
            'min_time': min(times),
            'max_time': max(times),
            'std_dev': statistics.stdev(times) if len(times) > 1 else 0,
        }

        print(f"\nData Enrichment Performance:")
        print(f"  Points enriched: {len(blender_coords)}")
        print(f"  Average time: {statistics.mean(times):.4f}s")
        print(f"  Min/Max time: {min(times):.4f}s / {max(times):.4f}s")
        return metrics

    @memory_profiler.profile
    def memory_profile_full_workflow(self, srt_file: str):
        """Profile memory usage of full workflow."""
        print("\nMemory profiling full workflow...")

        parser = SRTParser(srt_file)
        gps_points = parser.parse()

        converter = CoordinateConverter(gps_points, scale_factor=1000.0)
        blender_coords = converter.to_blender_coordinates()

        metrics = compute_enriched_metrics(blender_coords)

        return len(gps_points), len(blender_coords), len(metrics['speeds'])

    def profile_with_cprofile(self, srt_file: str):
        """Profile performance with cProfile."""
        print("\nRunning cProfile analysis...")

        profiler = cProfile.Profile()
        profiler.enable()

        # Run full workflow
        parser = SRTParser(srt_file)
        gps_points = parser.parse()
        converter = CoordinateConverter(gps_points, scale_factor=1000.0)
        blender_coords = converter.to_blender_coordinates()
        metrics = compute_enriched_metrics(blender_coords)

        profiler.disable()

        # Save profile stats
        stats_file = Path(__file__).parent / "profile_stats.prof"
        profiler.dump_stats(str(stats_file))

        # Print top time consumers
        stats = pstats.Stats(profiler)
        stats.sort_stats('cumulative')
        stats.print_stats(20)  # Top 20 functions

        return stats_file

    def save_results(self, output_file: str):
        """Save benchmark results to JSON."""
        with open(output_file, 'w') as f:
            json.dump(self.results, f, indent=2)
        print(f"\nBenchmark results saved to: {output_file}")


class DataValidator:
    """Validate GPS tracking data accuracy and consistency."""

    def __init__(self):
        self.validation_results = {}

    def validate_gps_points(self, gps_points):
        """Validate parsed GPS points."""
        issues = []

        if not gps_points:
            issues.append("No GPS points found")
            return issues

        # Check coordinate ranges
        for i, point in enumerate(gps_points):
            if not (-180 <= point.longitude <= 180):
                issues.append(f"Invalid longitude at point {i}: {point.longitude}")
            if not (-90 <= point.latitude <= 90):
                issues.append(f"Invalid latitude at point {i}: {point.latitude}")
            if point.altitude < -500 or point.altitude > 10000:  # Reasonable flight altitudes
                issues.append(f"Unusual altitude at point {i}: {point.altitude}m")

        # Check timestamp progression
        for i in range(1, len(gps_points)):
            if gps_points[i].timestamp <= gps_points[i-1].timestamp:
                issues.append(f"Non-increasing timestamp at point {i}")

        # Check for duplicate coordinates
        coord_set = set()
        duplicates = 0
        for point in gps_points:
            coord_tuple = (point.longitude, point.latitude, point.altitude)
            if coord_tuple in coord_set:
                duplicates += 1
            coord_set.add(coord_tuple)

        if duplicates > len(gps_points) * 0.5:  # More than 50% duplicates
            issues.append(f"High number of duplicate coordinates: {duplicates}")

        self.validation_results['gps_points'] = {
            'total_points': len(gps_points),
            'issues': issues,
            'duplicate_coords': duplicates,
            'time_span': gps_points[-1].timestamp - gps_points[0].timestamp if gps_points else 0
        }

        return issues

    def validate_speed_calculations(self, metrics):
        """Validate computed speed calculations."""
        issues = []
        speeds = metrics.get('speeds', [])

        if not speeds:
            issues.append("No speed data found")
            return issues

        # Check for unrealistic speeds (> 200 km/h for drones)
        max_reasonable_speed = 200 * 1000 / 3600  # 200 km/h in m/s
        high_speeds = [i for i, speed in enumerate(speeds) if speed > max_reasonable_speed]

        if high_speeds:
            issues.append(f"Unrealistic speeds detected at points: {high_speeds[:10]}...")  # Show first 10

        # Check for negative speeds
        negative_speeds = [i for i, speed in enumerate(speeds) if speed < 0]
        if negative_speeds:
            issues.append(f"Negative speeds detected at points: {negative_speeds}")

        # Statistical analysis
        if len(speeds) > 1:
            avg_speed = statistics.mean(speeds)
            max_speed = max(speeds)
            std_dev = statistics.stdev(speeds)

            if std_dev > avg_speed * 2:  # High variance
                issues.append(f"High speed variance detected (std: {std_dev:.2f}, avg: {avg_speed:.2f})")

        self.validation_results['speeds'] = {
            'total_speeds': len(speeds),
            'avg_speed': statistics.mean(speeds) if speeds else 0,
            'max_speed': max(speeds) if speeds else 0,
            'high_speed_count': len(high_speeds),
            'issues': issues
        }

        return issues

    def validate_coordinate_conversion(self, gps_points, blender_coords):
        """Validate coordinate conversion accuracy."""
        issues = []

        if len(gps_points) != len(blender_coords):
            issues.append(f"Point count mismatch: GPS={len(gps_points)}, Blender={len(blender_coords)}")

        # Check for NaN or infinite values
        for i, (x, y, z, t) in enumerate(blender_coords):
            if not all(math.isfinite(val) for val in [x, y, z, t]):
                issues.append(f"Invalid coordinate at point {i}: ({x}, {y}, {z}, {t})")

        # Check relative positioning
        if len(blender_coords) >= 2:
            distances = []
            for i in range(1, len(blender_coords)):
                x1, y1, z1, _ = blender_coords[i-1]
                x2, y2, z2, _ = blender_coords[i]
                dist = math.sqrt((x2-x1)**2 + (y2-y1)**2 + (z2-z1)**2)
                distances.append(dist)

            if distances:
                max_dist = max(distances)
                if max_dist > 10000:  # 10km jump seems excessive
                    issues.append(f"Large coordinate jump detected: {max_dist:.2f}m")

        self.validation_results['coordinate_conversion'] = {
            'input_points': len(gps_points),
            'output_points': len(blender_coords),
            'issues': issues
        }

        return issues

    def generate_validation_report(self, output_file: str):
        """Generate comprehensive validation report."""
        with open(output_file, 'w') as f:
            json.dump(self.validation_results, f, indent=2)

        print(f"\nValidation report saved to: {output_file}")
        return self.validation_results


def run_comprehensive_testing(srt_file: str):
    """Run comprehensive performance and validation testing."""
    print("=" * 60)
    print("GPS TRACKING SYSTEM - COMPREHENSIVE TESTING")
    print("=" * 60)

    # Performance benchmarking
    benchmark = PerformanceBenchmark()

    print("\n1. PERFORMANCE BENCHMARKING")
    print("-" * 30)

    gps_points = benchmark.benchmark_srt_parsing(srt_file)
    blender_coords = benchmark.benchmark_coordinate_conversion(gps_points)
    metrics = benchmark.benchmark_enrichment(blender_coords)

    # Memory profiling
    print("\n2. MEMORY PROFILING")
    print("-" * 20)
    benchmark.memory_profile_full_workflow(srt_file)

    # cProfile analysis
    print("\n3. DETAILED PROFILING")
    print("-" * 22)
    stats_file = benchmark.profile_with_cprofile(srt_file)

    # Data validation
    print("\n4. DATA VALIDATION")
    print("-" * 19)

    validator = DataValidator()

    gps_issues = validator.validate_gps_points(gps_points)
    if gps_issues:
        print("GPS Point Issues:")
        for issue in gps_issues[:5]:  # Show first 5 issues
            print(f"  - {issue}")
    else:
        print("GPS points validation: PASSED")

    speed_issues = validator.validate_speed_calculations(metrics)
    if speed_issues:
        print("Speed Calculation Issues:")
        for issue in speed_issues[:5]:
            print(f"  - {issue}")
    else:
        print("Speed calculations validation: PASSED")

    coord_issues = validator.validate_coordinate_conversion(gps_points, blender_coords)
    if coord_issues:
        print("Coordinate Conversion Issues:")
        for issue in coord_issues[:5]:
            print(f"  - {issue}")
    else:
        print("Coordinate conversion validation: PASSED")

    # Save results
    benchmark.save_results("benchmark_results.json")
    validator.generate_validation_report("validation_report.json")

    print("\n5. SUMMARY")
    print("-" * 10)
    print(f"Total GPS points processed: {len(gps_points)}")
    print(f"Total issues found: {len(gps_issues) + len(speed_issues) + len(coord_issues)}")
    print(f"Performance profile saved to: {stats_file}")

    return benchmark.results, validator.validation_results


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        srt_file = sys.argv[1]
    else:
        srt_file = "DJI_0010.SRT"  # Default

    run_comprehensive_testing(srt_file)
