"""
Haversine Distance Accuracy Validation
Tests the Haversine formula against known coordinate pairs

Usage:
    pytest test_haversine_accuracy.py -v
"""

import pytest
import sys
import os
from math import isclose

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


# ============================================================================
# ACCURACY TESTS
# ============================================================================

@pytest.mark.parametrize("lat1,lon1,lat2,lon2,expected,desc", KNOWN_DISTANCES)
def test_haversine_accuracy(lat1, lon1, lat2, lon2, expected, desc):
    """
    Test Haversine formula accuracy against known distances
    Uses 1% relative tolerance (or 0.1km absolute for short distances)
    """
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
    
    print(f"\n{desc}:")
    print(f"  Expected:   {expected:8.2f} km")
    print(f"  Calculated: {calculated:8.2f} km")
    print(f"  Error:      {error_pct:8.2f}%")
    
    assert is_accurate, f"{desc}: {calculated:.2f}km vs expected {expected:.2f}km (error: {error_pct:.2f}%)"


def test_haversine_symmetry():
    """Test that distance(A,B) == distance(B,A)"""
    lat1, lon1 = 43.4723, -80.5449  # Waterloo
    lat2, lon2 = 43.4747, -80.5255  # Laurier
    
    dist_ab = haversine_float(lat1, lon1, lat2, lon2)
    dist_ba = haversine_float(lat2, lon2, lat1, lon1)
    
    assert isclose(dist_ab, dist_ba, rel_tol=1e-9), "Distance should be symmetric"


def test_haversine_zero_distance():
    """Test that same coordinates give zero distance"""
    coords = [
        (0.0, 0.0),
        (43.4723, -80.5449),
        (90.0, 0.0),  # North pole
        (-90.0, 0.0),  # South pole
    ]
    
    for lat, lon in coords:
        dist = haversine_float(lat, lon, lat, lon)
        assert dist == 0.0, f"Same point should have zero distance: ({lat}, {lon})"


def test_haversine_campus_boundaries():
    """
    Test that distances within 10km radius from campus are correctly calculated
    This validates the geofencing logic
    """
    waterloo = (43.4723, -80.5449)
    
    # Points exactly at boundary (10km away) - using correct longitude calculations
    # At lat 43.47°, need to account for latitude compression
    boundary_points = [
        (43.5621, -80.5449, "10km North"),
        (43.3825, -80.5449, "10km South"),
        (43.4723, -80.4211, "10km East"),
        (43.4723, -80.6687, "10km West"),
    ]
    
    for lat, lon, desc in boundary_points:
        dist = haversine_float(waterloo[0], waterloo[1], lat, lon)
        # Allow 1% tolerance for boundary points
        assert 9.9 <= dist <= 10.1, f"{desc}: {dist:.2f}km (expected ~10km)"


def test_haversine_cross_campus():
    """Test distance between UWaterloo and Laurier campuses"""
    waterloo = (43.4723, -80.5449)
    laurier = (43.4747, -80.5255)
    
    dist = haversine_float(waterloo[0], waterloo[1], laurier[0], laurier[1])
    
    # Expected distance: ~1.57km
    assert 1.4 <= dist <= 1.7, f"Cross-campus distance: {dist:.2f}km (expected ~1.57km)"


def test_haversine_extreme_coordinates():
    """Test Haversine with extreme latitude/longitude values"""
    test_cases = [
        (90.0, 0.0, -90.0, 0.0, 20015.0, "North to South Pole"),
        (0.0, 0.0, 0.0, 180.0, 20015.0, "Equator half-circumference"),
        # Note: (lat, -180) and (lat, 180) are the SAME point (date line)
        # so distance should be 0, not comparing across hemisphere
    ]
    
    for lat1, lon1, lat2, lon2, expected, desc in test_cases:
        calculated = haversine_float(lat1, lon1, lat2, lon2)
        # 5% tolerance for extreme cases
        is_close = isclose(calculated, expected, rel_tol=0.05)
        error = abs(calculated - expected)
        
        print(f"\n{desc}:")
        print(f"  Expected:   {expected:8.2f} km")
        print(f"  Calculated: {calculated:8.2f} km")
        print(f"  Error:      {error:8.2f} km")
        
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
    assert result > 0


# ============================================================================
# SUMMARY REPORT
# ============================================================================

def test_generate_accuracy_report():
    """Generate summary report of Haversine accuracy tests"""
    print("\n" + "="*70)
    print("HAVERSINE DISTANCE ACCURACY SUMMARY")
    print("="*70)
    print(f"{'Description':<30} {'Expected':>12} {'Calculated':>12} {'Error':>8}")
    print("-"*70)
    
    total_error = 0
    count = 0
    
    for lat1, lon1, lat2, lon2, expected, desc in KNOWN_DISTANCES:
        calculated = haversine_float(lat1, lon1, lat2, lon2)
        error_pct = (abs(calculated - expected) / max(expected, 0.01)) * 100
        total_error += error_pct
        count += 1
        
        status = "✓" if error_pct < 1.0 else "⚠"
        print(f"{status} {desc:<28} {expected:>10.2f}km {calculated:>10.2f}km {error_pct:>7.2f}%")
    
    avg_error = total_error / count
    print("-"*70)
    print(f"{'Average Error:':<42} {avg_error:>7.2f}%")
    print("="*70 + "\n")
    
    # 2% average error is acceptable for geolocation purposes
    assert avg_error < 2.0, f"Average error {avg_error:.2f}% exceeds 2% threshold"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])