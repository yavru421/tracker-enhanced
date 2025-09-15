"""
Comprehensive test suite for GPS to Blender tracking system.
Tests all phases: parsing, coordinate conversion, enrichment, script generation.
"""
import pytest
import json
import math
from pathlib import Path
import tempfile
import sys
import os

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from tracker_enhanced.core import GPSPoint, SRTParser, CoordinateConverter, MP4MetadataExtractor
from tracker_enhanced.phase1_enrich import compute_enriched_metrics, export_metadata, generate_enriched_blender_script
from tracker_enhanced.phase2_visuals import generate_waypoint_marker_script
from tracker_enhanced.phase4_integration import generate_camera_follow_script, export_csv


class TestGPSPoint:
    """Test GPSPoint data structure."""

    def test_gps_point_creation(self):
        point = GPSPoint(-89.7248, 44.3567, 14.5, 1.0)
        assert point.longitude == -89.7248
        assert point.latitude == 44.3567
        assert point.altitude == 14.5
        assert point.timestamp == 1.0

    def test_gps_point_repr(self):
        point = GPSPoint(-89.7248, 44.3567, 14.5, 1.0)
        repr_str = repr(point)
        assert "GPSPoint" in repr_str
        assert "-89.724800" in repr_str
        assert "44.356700" in repr_str


class TestSRTParser:
    """Test SRT file parsing functionality."""

    @pytest.fixture
    def sample_srt_content(self):
        return """1
00:00:01,000 --> 00:00:02,000
GPS(-89.7248,44.3567,14) BAROMETER:46.7

2
00:00:02,000 --> 00:00:03,000
GPS(-89.7249,44.3568,15) BAROMETER:46.8

3
00:00:03,000 --> 00:00:04,000
GPS(-89.7250,44.3569,16) BAROMETER:46.9
"""

    @pytest.fixture
    def temp_srt_file(self, sample_srt_content):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.SRT', delete=False) as f:
            f.write(sample_srt_content)
            f.flush()
            yield f.name
        os.unlink(f.name)

    def test_parse_timestamp(self):
        parser = SRTParser("dummy.srt")
        # Test various timestamp formats
        assert parser._parse_timestamp("00:00:01,000 --> 00:00:02,000") == 1.0
        assert parser._parse_timestamp("00:01:30,500 --> 00:01:31,500") == 90.5
        assert parser._parse_timestamp("01:00:00,000 --> 01:00:01,000") == 3600.0

    def test_parse_srt_file(self, temp_srt_file):
        parser = SRTParser(temp_srt_file)
        points = parser.parse()

        assert len(points) == 3

        # Check first point
        assert points[0].longitude == -89.7248
        assert points[0].latitude == 44.3567
        assert points[0].altitude == 14.0
        assert points[0].timestamp == 1.0

        # Check progression
        assert points[1].longitude == -89.7249
        assert points[2].longitude == -89.7250

    def test_parse_malformed_srt(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.SRT', delete=False) as f:
            f.write("Invalid content\nNo GPS data here")
            f.flush()
            parser = SRTParser(f.name)
            points = parser.parse()
            assert len(points) == 0
        os.unlink(f.name)


class TestCoordinateConverter:
    """Test GPS to Blender coordinate conversion."""

    @pytest.fixture
    def sample_gps_points(self):
        return [
            GPSPoint(-89.7248, 44.3567, 14.0, 1.0),
            GPSPoint(-89.7249, 44.3568, 15.0, 2.0),
            GPSPoint(-89.7247, 44.3569, 16.0, 3.0),
        ]

    def test_coordinate_conversion(self, sample_gps_points):
        converter = CoordinateConverter(sample_gps_points, scale_factor=1000.0)
        blender_coords = converter.to_blender_coordinates()

        assert len(blender_coords) == 3

        # First point should be origin
        assert blender_coords[0][0] == 0.0  # x
        assert blender_coords[0][1] == 0.0  # y
        assert blender_coords[0][2] == 0.0  # z (relative altitude)
        assert blender_coords[0][3] == 1.0  # timestamp

        # Check that coordinates are reasonable (not NaN or infinite)
        for x, y, z, t in blender_coords:
            assert math.isfinite(x)
            assert math.isfinite(y)
            assert math.isfinite(z)
            assert math.isfinite(t)

    def test_empty_gps_points(self):
        converter = CoordinateConverter([], scale_factor=1000.0)
        blender_coords = converter.to_blender_coordinates()
        assert len(blender_coords) == 0

    def test_single_gps_point(self):
        single_point = [GPSPoint(-89.7248, 44.3567, 14.0, 1.0)]
        converter = CoordinateConverter(single_point, scale_factor=1000.0)
        blender_coords = converter.to_blender_coordinates()

        assert len(blender_coords) == 1
        assert blender_coords[0] == (0.0, 0.0, 0.0, 1.0)


class TestPhase1Enrichment:
    """Test Phase 1 data enrichment functionality."""

    @pytest.fixture
    def sample_blender_coords(self):
        return [
            (0.0, 0.0, 0.0, 1.0),
            (10.0, 0.0, 5.0, 2.0),
            (20.0, 10.0, 10.0, 3.0),
            (15.0, 20.0, 15.0, 4.0),
        ]

    def test_compute_enriched_metrics(self, sample_blender_coords):
        metrics = compute_enriched_metrics(sample_blender_coords)

        assert "speeds" in metrics
        assert "headings" in metrics
        assert "segment_distances" in metrics
        assert "altitudes" in metrics
        assert "timestamps" in metrics

        speeds = metrics["speeds"]
        assert len(speeds) == 4
        assert speeds[0] == 0.0  # First point has zero speed

        # Check that speeds are non-negative
        for speed in speeds:
            assert speed >= 0.0

        # Check that altitudes match original z-coordinates
        altitudes = metrics["altitudes"]
        expected_altitudes = [coord[2] for coord in sample_blender_coords]
        assert altitudes == expected_altitudes

    def test_export_metadata(self, sample_blender_coords):
        metrics = compute_enriched_metrics(sample_blender_coords)

        with tempfile.TemporaryDirectory() as temp_dir:
            output_base = os.path.join(temp_dir, "test_flight")
            json_path = export_metadata(metrics, output_base)

            assert json_path.exists()
            assert json_path.suffix == ".json"

            # Verify JSON content
            with open(json_path, 'r') as f:
                loaded_metrics = json.load(f)

            assert loaded_metrics["speeds"] == metrics["speeds"]
            assert loaded_metrics["altitudes"] == metrics["altitudes"]

    def test_generate_enriched_blender_script(self, sample_blender_coords):
        metrics = compute_enriched_metrics(sample_blender_coords)

        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            generate_enriched_blender_script(
                sample_blender_coords, metrics, f.name, 24.0
            )

            # Read and verify script content
            with open(f.name, 'r') as script_file:
                script_content = script_file.read()

            assert "gps_coordinates = [" in script_content
            assert "speeds = [" in script_content
            assert "USE_ALTITUDE_GRADIENT = True" in script_content
            assert "flight['speeds'] = speeds" in script_content
            assert "FlightPath" in script_content

        os.unlink(f.name)


class TestPhase2Visuals:
    """Test Phase 2 visual markers functionality."""

    def test_generate_waypoint_marker_script(self):
        sample_coords = [
            (0.0, 0.0, 0.0, 1.0),
            (10.0, 0.0, 5.0, 2.0),
            (20.0, 10.0, 10.0, 3.0),  # Highest altitude
            (15.0, 20.0, 8.0, 4.0),
        ]

        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            generate_waypoint_marker_script(sample_coords, f.name)

            with open(f.name, 'r') as script_file:
                script_content = script_file.read()

            assert "StartMarker" in script_content
            assert "EndMarker" in script_content
            assert "MaxAlt" in script_content
            assert "START" in script_content
            assert "END" in script_content

        os.unlink(f.name)

    def test_empty_coordinates_marker_script(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            generate_waypoint_marker_script([], f.name)

            with open(f.name, 'r') as script_file:
                script_content = script_file.read()

            assert "No coordinates" in script_content

        os.unlink(f.name)


class TestPhase4Integration:
    """Test Phase 4 camera and CSV integration."""

    def test_generate_camera_follow_script(self):
        sample_coords = [
            (0.0, 0.0, 0.0, 1.0),
            (10.0, 0.0, 5.0, 2.0),
        ]

        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            generate_camera_follow_script(sample_coords, f.name, distance_back=25.0, height=12.0)

            with open(f.name, 'r') as script_file:
                script_content = script_file.read()

            assert "camera follow" in script_content.lower()
            assert "25.0" in script_content  # distance_back
            assert "12.0" in script_content  # height
            assert "TRACK_TO" in script_content

        os.unlink(f.name)

    def test_export_csv(self):
        sample_coords = [
            (0.0, 0.0, 0.0, 1.0),
            (10.0, 5.0, 2.5, 2.5),
            (20.0, 10.0, 5.0, 4.0),
        ]

        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            export_csv(sample_coords, f.name)

            with open(f.name, 'r') as csv_file:
                csv_content = csv_file.read()

            lines = csv_content.strip().split('\n')
            assert lines[0] == "frame,x,y,z,time_s"
            assert len(lines) == 4  # Header + 3 data lines

            # Check first data line
            assert "2,0.000000,0.000000,0.000000,1.000" in lines[1]

        os.unlink(f.name)


class TestMP4MetadataExtractor:
    """Test MP4 metadata extraction."""

    def test_mp4_extractor_no_exiftool(self):
        # Test behavior when exiftool is not available
        with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as f:
            extractor = MP4MetadataExtractor(f.name)
            metadata = extractor.extract_metadata()
            # Should return empty dict if exiftool fails
            assert isinstance(metadata, dict)

            frame_rate = extractor.get_frame_rate(default=30.0)
            assert frame_rate == 30.0  # Should return default

        os.unlink(f.name)


class TestIntegrationWorkflow:
    """Integration tests for complete workflow."""

    def test_end_to_end_workflow(self):
        """Test the complete workflow from SRT parsing to script generation."""
        # Create sample SRT content
        srt_content = """1
00:00:01,000 --> 00:00:02,000
GPS(-89.7248,44.3567,14) BAROMETER:46.7

2
00:00:02,000 --> 00:00:03,000
GPS(-89.7249,44.3568,15) BAROMETER:46.8

3
00:00:03,000 --> 00:00:04,000
GPS(-89.7250,44.3569,16) BAROMETER:46.9
"""

        with tempfile.TemporaryDirectory() as temp_dir:
            # Create SRT file
            srt_path = os.path.join(temp_dir, "test.srt")
            with open(srt_path, 'w') as f:
                f.write(srt_content)

            # Parse SRT
            parser = SRTParser(srt_path)
            gps_points = parser.parse()
            assert len(gps_points) == 3

            # Convert coordinates
            converter = CoordinateConverter(gps_points, scale_factor=1000.0)
            blender_coords = converter.to_blender_coordinates()
            assert len(blender_coords) == 3

            # Compute metrics
            metrics = compute_enriched_metrics(blender_coords)
            assert len(metrics["speeds"]) == 3

            # Generate all output files
            base_name = os.path.join(temp_dir, "test_flight")

            # Main script
            script_path = f"{base_name}.py"
            generate_enriched_blender_script(blender_coords, metrics, script_path, 24.0)
            assert os.path.exists(script_path)

            # Metadata JSON
            json_path = export_metadata(metrics, base_name)
            assert json_path.exists()

            # Markers script
            markers_path = f"{base_name}_markers.py"
            generate_waypoint_marker_script(blender_coords, markers_path)
            assert os.path.exists(markers_path)

            # Camera script
            camera_path = f"{base_name}_camera.py"
            generate_camera_follow_script(blender_coords, camera_path)
            assert os.path.exists(camera_path)

            # CSV export
            csv_path = f"{base_name}.csv"
            export_csv(blender_coords, csv_path)
            assert os.path.exists(csv_path)

            # Verify all files contain expected content
            with open(script_path, 'r') as f:
                script_content = f.read()
                assert "gps_coordinates = [" in script_content
                assert "FlightPath" in script_content


class TestPerformanceAndEdgeCases:
    """Test performance and edge cases."""

    def test_large_dataset_performance(self):
        """Test with a large number of GPS points."""
        # Generate 1000 GPS points
        points = []
        for i in range(1000):
            lon = -89.7248 + i * 0.0001
            lat = 44.3567 + i * 0.0001
            alt = 14.0 + i * 0.1
            timestamp = float(i + 1)
            points.append(GPSPoint(lon, lat, alt, timestamp))

        # Test conversion
        converter = CoordinateConverter(points, scale_factor=1000.0)
        blender_coords = converter.to_blender_coordinates()
        assert len(blender_coords) == 1000

        # Test metrics computation
        metrics = compute_enriched_metrics(blender_coords)
        assert len(metrics["speeds"]) == 1000

    def test_extreme_coordinates(self):
        """Test with extreme coordinate values."""
        extreme_points = [
            GPSPoint(-180.0, -90.0, 0.0, 1.0),    # South Pole
            GPSPoint(180.0, 90.0, 8848.0, 2.0),   # North Pole, Everest height
            GPSPoint(0.0, 0.0, -400.0, 3.0),      # Null Island, below sea level
        ]

        converter = CoordinateConverter(extreme_points, scale_factor=1000.0)
        blender_coords = converter.to_blender_coordinates()

        # Ensure no infinite or NaN values
        for x, y, z, t in blender_coords:
            assert math.isfinite(x)
            assert math.isfinite(y)
            assert math.isfinite(z)
            assert math.isfinite(t)

    def test_identical_coordinates(self):
        """Test behavior with identical GPS coordinates (stationary)."""
        identical_points = [
            GPSPoint(-89.7248, 44.3567, 14.0, 1.0),
            GPSPoint(-89.7248, 44.3567, 14.0, 2.0),
            GPSPoint(-89.7248, 44.3567, 14.0, 3.0),
        ]

        converter = CoordinateConverter(identical_points, scale_factor=1000.0)
        blender_coords = converter.to_blender_coordinates()

        # All should map to origin
        for x, y, z, t in blender_coords:
            assert x == 0.0
            assert y == 0.0
            assert z == 0.0

        # Test metrics with zero movement
        metrics = compute_enriched_metrics(blender_coords)
        speeds = metrics["speeds"]
        assert speeds[0] == 0.0  # First point
        assert all(speed == 0.0 for speed in speeds[1:])  # All subsequent speeds should be 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
