#!/usr/bin/env python3
"""
CampusYap Performance Benchmarking Suite
Runs all performance tests and generates comprehensive report

Usage:
    python run_benchmarks.py
    python run_benchmarks.py --quick  # Skip engagement seeding for faster tests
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
    parser.add_argument('--output-dir', default='../docs', help='Output directory for reports')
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
    report_path = output_dir / 'test_report.md'
    
    # Step 1: Run Haversine accuracy tests
    success = run_command(
        'pytest test_haversine_accuracy.py -v',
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
    
    # Step 3: Generate performance report
    if not benchmark_json.exists():
        print(f"\n❌ Benchmark results not found at {benchmark_json}")
        sys.exit(1)
    
    print(f"\n{'='*70}")
    print("Generating Performance Report")
    print(f"{'='*70}")
    
    # Import and run report generator
    sys.path.insert(0, str(Path(__file__).parent))
    from test_performance import generate_report
    
    try:
        generate_report(str(benchmark_json), str(report_path))
        print(f"\n✅ Report saved to: {report_path}")
    except Exception as e:
        print(f"\n❌ Failed to generate report: {e}")
        sys.exit(1)
    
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
    print(f"   - Performance Report: {report_path}")
    print(f"   - Raw Benchmark Data: {benchmark_json}")
    print(f"\n📖 Review the report for detailed analysis and recommendations.")
    print(f"\n💡 Next steps:")
    print(f"   1. Review {report_path} for performance insights")
    print(f"   2. Check if all queries meet <300ms target")
    print(f"   3. Implement recommended optimizations if needed")
    print(f"   4. Re-run benchmarks after optimizations")
    print("="*70 + "\n")


if __name__ == '__main__':
    main()