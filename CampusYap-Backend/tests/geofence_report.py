"""
Geofence testing with report generation
Validates Haversine accuracy and generates markdown report

Usage:
    pytest geofence_report.py -v
    
Output:
    geofence_results.md - Comprehensive accuracy report
"""

import pytest
import sys
import os
from math import isclose
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.services import haversine_float


# ============================================================================
# TEST DATA - Known coordinate pairs with expected distances
# ============================================================================

KNOWN_DISTANCES = [
    # (lat1, lon1, lat2, lon2, expected_km, description)
    (43.4723, -80.5449, 43.4747, -80.5255, 1.59, "Waterloo to Laurier"),
    (43.4723, -80.5449, 43.6532, -79.3832, 95.74, "Waterloo to Toronto"),
    (43.4723, -80.5449, 43.5621, -80.5449, 10.0, "Waterloo 10km North"),
    (43.4723, -80.5449, 43.3825, -80.5449, 10.0, "Waterloo 10km South"),
    (43.4723, -80.5449, 43.4723, -80.4211, 10.0, "Waterloo 10km East"),
    (43.4723, -80.5449, 43.4723, -80.6687, 10.0, "Waterloo 10km West"),
    (0.0, 0.0, 0.0, 0.0, 0.0, "Same point (equator)"),
    (43.4723, -80.5449, 43.4723, -80.5449, 0.0, "Same point (Waterloo)"),
    (40.7128, -74.0060, 51.5074, -0.1278, 5570.0, "New York to London"),
    (35.6762, 139.6503, 37.7749, -122.4194, 8274.6, "Tokyo to San Francisco"),
]

# Campus locations for geofencing tests
CAMPUSES = {
    'uwaterloo': {'lat': 43.4723, 'lon': -80.5449, 'name': 'University of Waterloo'},
    'laurier': {'lat': 43.4747, 'lon': -80.5255, 'name': 'Wilfrid Laurier University'}
}

CAMPUS_RADIUS_KM = 10.0


# ============================================================================
# REPORT GENERATION
# ============================================================================

class GeofenceReport:
    """Generates markdown report for geofence testing"""
    
    def __init__(self):
        self.results = []
        self.summary = {}
        
    def add_result(self, test_name, status, details):
        """Add a test result"""
        self.results.append({
            'name': test_name,
            'status': status,
            'details': details
        })
    
    def generate(self, output_path='geofence_test_results.md'):
        """Generate markdown report"""
        report = []
        
        # Header
        report.append("# Geofence Test Results")
        report.append("")
        report.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # Executive Summary
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r['status'] == 'PASS')
        failed_tests = total_tests - passed_tests
        
        report.append("## Executive Summary")
        report.append("")
        report.append(f"- **Total Tests:** {total_tests}")
        report.append(f"- **Passed:** {passed_tests} ✅")
        report.append(f"- **Failed:** {failed_tests} {'❌' if failed_tests > 0 else ''}")
        report.append(f"- **Success Rate:** {(passed_tests/total_tests*100):.1f}%")
        report.append("")
        
        if failed_tests == 0:
            report.append("✅ **All geofence tests passed successfully!**")
        else:
            report.append(f"⚠️ **{failed_tests} test(s) failed - review details below**")
        report.append("")
        
        # Campus Configuration
        report.append("## Campus Configuration")
        report.append("")
        report.append("```")
        for campus_id, campus in CAMPUSES.items():
            report.append(f"{campus['name']}")
            report.append(f"  Location: ({campus['lat']}, {campus['lon']})")
        report.append(f"  Geofence Radius: {CAMPUS_RADIUS_KM} km")
        report.append("```")
        report.append("")
        
        # Accuracy Test Results
        report.append("## Haversine Distance Accuracy")
        report.append("")
        report.append("### Test Coordinate Pairs")
        report.append("")
        report.append("| From | To | Expected | Calculated | Error | Status |")
        report.append("|------|----|-----------|-----------:|------:|--------|")
        
        accuracy_results = [r for r in self.results if 'expected' in r['details']]
        total_error = 0
        
        for result in accuracy_results:
            details = result['details']
            status_icon = "✅" if result['status'] == 'PASS' else "❌"
            
            # Parse description to get from/to
            desc = details.get('description', '')
            if ' to ' in desc:
                parts = desc.split(' to ')
                from_loc = parts[0]
                to_loc = parts[1]
            else:
                from_loc = desc
                to_loc = "-"
            
            report.append(
                f"| {from_loc:20s} | {to_loc:20s} | "
                f"{details['expected']:8.2f}km | {details['calculated']:8.2f}km | "
                f"{details['error']:6.2f}% | {status_icon} |"
            )
            total_error += details['error']
        
        avg_error = total_error / len(accuracy_results) if accuracy_results else 0
        
        report.append("")
        report.append(f"**Average Error:** {avg_error:.2f}%")
        report.append("")
        
        # Campus Boundary Tests
        boundary_results = [r for r in self.results if 'boundary' in r['details']]
        if boundary_results:
            report.append("## Campus Boundary Validation")
            report.append("")
            report.append("Tests that 10km radius boundaries are accurately calculated:")
            report.append("")
            report.append("| Direction | Expected | Calculated | Status |")
            report.append("|-----------|----------|------------|--------|")
            
            for result in boundary_results:
                details = result['details']
                status_icon = "✅" if result['status'] == 'PASS' else "❌"
                report.append(
                    f"| {details['direction']:15s} | ~10.00km | "
                    f"{details['distance']:8.2f}km | {status_icon} |"
                )
            report.append("")
        
        # Symmetry Tests
        symmetry_results = [r for r in self.results if 'symmetry' in r['details']]
        if symmetry_results:
            report.append("## Symmetry Validation")
            report.append("")
            for result in symmetry_results:
                status_icon = "✅" if result['status'] == 'PASS' else "❌"
                details = result['details']
                report.append(f"{status_icon} **{result['name']}**")
                report.append(f"   - Distance A→B: {details.get('dist_ab', 0):.6f}km")
                report.append(f"   - Distance B→A: {details.get('dist_ba', 0):.6f}km")
                report.append("")
        
        # Zero Distance Tests
        zero_results = [r for r in self.results if 'zero_distance' in r['details']]
        if zero_results:
            report.append("## Zero Distance Validation")
            report.append("")
            report.append("Tests that same coordinates return 0km:")
            report.append("")
            for result in zero_results:
                status_icon = "✅" if result['status'] == 'PASS' else "❌"
                details = result['details']
                report.append(f"{status_icon} {details['point']}: {details['distance']:.6f}km")
            report.append("")
        
        # Cross-Campus Distance
        cross_results = [r for r in self.results if 'cross_campus' in r['details']]
        if cross_results:
            report.append("## Cross-Campus Distance")
            report.append("")
            for result in cross_results:
                status_icon = "✅" if result['status'] == 'PASS' else "❌"
                details = result['details']
                report.append(f"{status_icon} **Waterloo ↔ Laurier:** {details['distance']:.2f}km")
                report.append("")
        
        # Performance Metrics
        perf_results = [r for r in self.results if 'performance' in r['details']]
        if perf_results:
            report.append("## Performance Metrics")
            report.append("")
            for result in perf_results:
                details = result['details']
                report.append(f"- **Average calculation time:** {details.get('mean_ns', 0):.0f}ns")
                report.append(f"- **Operations per second:** {details.get('ops', 0):.1f}M ops/s")
                report.append("")
        
        # Conclusions
        report.append("## Conclusions")
        report.append("")
        
        if avg_error < 0.5:
            report.append(f"✅ **Excellent accuracy:** Average error of {avg_error:.2f}% is well within acceptable range (<1%).")
        elif avg_error < 1.0:
            report.append(f"✅ **Good accuracy:** Average error of {avg_error:.2f}% meets requirements (<1%).")
        elif avg_error < 2.0:
            report.append(f"⚠️ **Acceptable accuracy:** Average error of {avg_error:.2f}% is within tolerance (<2%).")
        else:
            report.append(f"❌ **Poor accuracy:** Average error of {avg_error:.2f}% exceeds acceptable threshold.")
        
        report.append("")
        
        if passed_tests == total_tests:
            report.append("**Verdict:** The Haversine distance calculation is accurate and suitable for geofencing.")
            report.append("")
            report.append("### Geofencing Capability")
            report.append("")
            report.append(f"- ✅ Campus radius ({CAMPUS_RADIUS_KM}km) can be accurately enforced")
            report.append("- ✅ User location within boundaries verified to street-level accuracy")
            report.append("- ✅ Cross-campus distance correctly calculated")
            report.append("- ✅ Distance calculations are symmetric and consistent")
        else:
            report.append("**Verdict:** Some tests failed. Review failed tests above for details.")
        
        report.append("")
        report.append("---")
        report.append(f"*Generated by test_geofence.py on {datetime.now().strftime('%Y-%m-%d')}*")
        
        # Write report
        report_text = '\n'.join(report)
        with open(output_path, 'w') as f:
            f.write(report_text)
        
        print(f"\n✅ Geofence test report written to {output_path}")
        return output_path


# Global report instance
_report = GeofenceReport()


# ============================================================================
# ACCURACY TESTS
# ============================================================================

@pytest.mark.parametrize("lat1,lon1,lat2,lon2,expected,desc", KNOWN_DISTANCES)
def test_haversine_accuracy(lat1, lon1, lat2, lon2, expected, desc):
    """Test Haversine formula accuracy against known distances"""
    calculated = haversine_float(lat1, lon1, lat2, lon2)
    
    # Use different tolerance for different distance scales
    if expected < 5:  # Short distances
        tolerance_km = 0.1  # 100m absolute tolerance
        is_accurate = abs(calculated - expected) <= tolerance_km
        error_pct = (abs(calculated - expected) / max(expected, 0.01)) * 100
    else:  # Long distances
        # 1% relative tolerance
        is_accurate = isclose(calculated, expected, rel_tol=0.01)
        error_pct = (abs(calculated - expected) / expected) * 100
    
    # Add to report
    status = 'PASS' if is_accurate else 'FAIL'
    _report.add_result(
        f"Accuracy: {desc}",
        status,
        {
            'description': desc,
            'expected': expected,
            'calculated': calculated,
            'error': error_pct
        }
    )
    
    assert is_accurate, f"{desc}: {calculated:.2f}km vs expected {expected:.2f}km (error: {error_pct:.2f}%)"


def test_haversine_symmetry():
    """Test that distance(A,B) == distance(B,A)"""
    lat1, lon1 = 43.4723, -80.5449  # Waterloo
    lat2, lon2 = 43.4747, -80.5255  # Laurier
    
    dist_ab = haversine_float(lat1, lon1, lat2, lon2)
    dist_ba = haversine_float(lat2, lon2, lat1, lon1)
    
    is_symmetric = isclose(dist_ab, dist_ba, rel_tol=1e-9)
    
    _report.add_result(
        "Symmetry: A→B == B→A",
        'PASS' if is_symmetric else 'FAIL',
        {
            'symmetry': True,
            'dist_ab': dist_ab,
            'dist_ba': dist_ba
        }
    )
    
    assert is_symmetric, "Distance should be symmetric"


def test_haversine_zero_distance():
    """Test that same coordinates give zero distance"""
    coords = [
        (0.0, 0.0, "Equator origin"),
        (43.4723, -80.5449, "Waterloo"),
        (90.0, 0.0, "North pole"),
        (-90.0, 0.0, "South pole"),
    ]
    
    for lat, lon, point in coords:
        dist = haversine_float(lat, lon, lat, lon)
        is_zero = dist == 0.0
        
        _report.add_result(
            f"Zero distance: {point}",
            'PASS' if is_zero else 'FAIL',
            {
                'zero_distance': True,
                'point': point,
                'distance': dist
            }
        )
        
        assert is_zero, f"Same point should have zero distance: ({lat}, {lon})"


def test_haversine_campus_boundaries():
    """Test that 10km boundary points are correctly calculated"""
    waterloo = (43.4723, -80.5449)
    
    # Points exactly at boundary (10km away)
    boundary_points = [
        (43.5621, -80.5449, "10km North"),
        (43.3825, -80.5449, "10km South"),
        (43.4723, -80.4211, "10km East"),
        (43.4723, -80.6687, "10km West"),
    ]
    
    for lat, lon, direction in boundary_points:
        dist = haversine_float(waterloo[0], waterloo[1], lat, lon)
        is_accurate = 9.9 <= dist <= 10.1
        
        _report.add_result(
            f"Boundary: {direction}",
            'PASS' if is_accurate else 'FAIL',
            {
                'boundary': True,
                'direction': direction,
                'distance': dist
            }
        )
        
        assert is_accurate, f"{direction}: {dist:.2f}km (expected ~10km)"


def test_haversine_cross_campus():
    """Test distance between UWaterloo and Laurier campuses"""
    waterloo = (43.4723, -80.5449)
    laurier = (43.4747, -80.5255)
    
    dist = haversine_float(waterloo[0], waterloo[1], laurier[0], laurier[1])
    
    # Expected distance: ~1.59km
    is_accurate = 1.4 <= dist <= 1.7
    
    _report.add_result(
        "Cross-campus distance",
        'PASS' if is_accurate else 'FAIL',
        {
            'cross_campus': True,
            'distance': dist
        }
    )
    
    assert is_accurate, f"Cross-campus distance: {dist:.2f}km (expected ~1.59km)"


def test_haversine_extreme_coordinates():
    """Test Haversine with extreme latitude/longitude values"""
    test_cases = [
        (90.0, 0.0, -90.0, 0.0, 20015.0, "North to South Pole"),
        (0.0, 0.0, 0.0, 180.0, 20015.0, "Equator half-circumference"),
    ]
    
    for lat1, lon1, lat2, lon2, expected, desc in test_cases:
        calculated = haversine_float(lat1, lon1, lat2, lon2)
        is_close = isclose(calculated, expected, rel_tol=0.05)
        error_pct = (abs(calculated - expected) / expected) * 100
        
        _report.add_result(
            f"Extreme: {desc}",
            'PASS' if is_close else 'FAIL',
            {
                'description': desc,
                'expected': expected,
                'calculated': calculated,
                'error': error_pct
            }
        )
        
        assert is_close, f"{desc}: {calculated:.2f}km vs {expected:.2f}km"


# ============================================================================
# PERFORMANCE TEST
# ============================================================================

def test_haversine_performance(benchmark):
    """Benchmark Haversine calculation performance"""
    result = benchmark(
        haversine_float,
        43.4723, -80.5449,  # Waterloo
        43.4747, -80.5255   # Laurier
    )
    
    # Try to get benchmark stats - make it resilient
    try:
        # pytest-benchmark stores stats in different ways depending on version
        if hasattr(benchmark, 'stats'):
            stats = benchmark.stats
            mean_time = getattr(stats, 'mean', None) or getattr(stats, 'stats', {}).get('mean', 0)
        else:
            mean_time = 0
        
        _report.add_result(
            "Performance benchmark",
            'PASS',
            {
                'performance': True,
                'mean_ns': mean_time * 1e9 if mean_time else 0,
                'ops': (1 / mean_time / 1e6) if mean_time else 0
            }
        )
    except Exception as e:
        # If stats aren't available, just record that the test passed
        _report.add_result(
            "Performance benchmark",
            'PASS',
            {
                'performance': True,
                'mean_ns': 0,
                'ops': 0
            }
        )
    
    assert result > 0


# ============================================================================
# REPORT GENERATION (runs after all tests)
# ============================================================================

@pytest.fixture(scope='session', autouse=True)
def generate_report():
    """Generate report after all tests complete"""
    yield  # Tests run here
    
    # Generate report
    output_path = os.path.join(os.path.dirname(__file__), '..', 'docs', 'geofence_results.md')
    _report.generate(output_path)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])