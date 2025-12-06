#!/usr/bin/env python3
"""
CampusYap Performance Benchmarking Suite
Runs all performance tests and saves raw results

Usage:
    python test_benchmarks.py
    python test_benchmarks.py --quick  # Skip engagement seeding for faster tests
"""

import subprocess
import sys
import os
from pathlib import Path
import argparse


def run_command(cmd, description):
    """Run shell command and handle errors"""
    print(f"\n{'='*70}")
    print(f"Running: {description}")
    print(f"{'='*70}")
    
    result = subprocess.run(cmd, shell=True, capture_output=False)
    
    if result.returncode != 0:
        print(f"\n❌ Error running: {description}")
        return False
    
    print(f"\n✅ Completed: {description}")
    return True


def check_dependencies():
    """Check if required packages are installed"""
    required = ['pytest', 'pytest-benchmark', 'faker']
    missing = []
    
    for package in required:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"❌ Missing required packages: {', '.join(missing)}")
        print(f"\nInstall with: pip install {' '.join(missing)}")
        return False
    
    return True


def main():
    parser = argparse.ArgumentParser(description='Run CampusYap performance benchmarks')
    parser.add_argument('--quick', action='store_true', help='Skip engagement seeding for faster tests')
    parser.add_argument('--output-dir', default='../docs', help='Output directory for results')
    args = parser.parse_args()
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    print("\n" + "="*70)
    print("CampusYap Performance Benchmarking Suite")
    print("="*70)
    
    # Create output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    benchmark_json = output_dir / 'benchmark_results.json'
    
    # Step 1: Run Haversine accuracy tests
    success = run_command(
        'pytest test_geofence.py -v',
        'Haversine Accuracy Validation'
    )
    if not success:
        print("\n⚠️  Haversine tests failed, continuing with benchmarks...")
    
    # Step 2: Run performance benchmarks
    benchmark_cmd = f'pytest test_performance.py -v --benchmark-only --benchmark-json={benchmark_json}'
    
    if args.quick:
        # Skip the engagement fixture to speed up tests
        benchmark_cmd += ' -k "not engagement"'
        print("\n📝 Running in QUICK mode (skipping engagement tests)")
    
    success = run_command(
        benchmark_cmd,
        'Feed Query Performance Benchmarks'
    )
    
    if not success:
        print("\n❌ Benchmarks failed. Check test output above.")
        sys.exit(1)
    
    # Step 3: Run geofence tests
    success = run_command(
        'pytest test_geofence.py -v',
        'Geofence Accuracy Tests'
    )
    if not success:
        print("\n⚠️  Geofence tests had issues")
    
    # Step 4: Run query plan analysis
    success = run_command(
        'pytest test_performance.py::test_query_plan_analysis -v -s',
        'Query Plan Analysis (Index Usage)'
    )
    
    # Final summary
    print("\n" + "="*70)
    print("BENCHMARK SUITE COMPLETE")
    print("="*70)
    print(f"\n📊 Results:")
    print(f"   - Raw Benchmark Data: {benchmark_json}")
    print(f"\n💡 Next steps:")
    print(f"   1. Write your own test_report.md based on the test results")
    print(f"   2. Review {benchmark_json} for detailed benchmark data")
    print(f"   3. Check if all queries meet <300ms target")
    print(f"   4. Document Haversine accuracy findings")
    print("="*70 + "\n")


if __name__ == '__main__':
    main()