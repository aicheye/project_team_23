# CampusYap Performance Benchmarking

Comprehensive performance testing tools for database query optimization and validation.

## Overview

This suite includes:
- **Feed query performance benchmarks** (5k posts, multiple sort types)
- **Haversine distance accuracy validation** (known coordinate pairs)
- **Query plan analysis** (SQLite EXPLAIN QUERY PLAN)
- **Automated report generation** (markdown format)

## Prerequisites

```bash
pip install pytest pytest-benchmark faker
```

## Quick Start

Run the complete benchmark suite:

```bash
python test_benchmarks.py
```

This will:
1. Validate Haversine accuracy against known distances
2. Benchmark feed queries with 5k mock posts
3. Generate a comprehensive performance report
4. Analyze query plans for index usage

Output: `../docs/test_report.md`

## Individual Test Suites

### 1. Feed Query Benchmarks

Tests feed performance with realistic data (5k posts, replies, votes):

```bash
# Run all benchmarks
pytest test_performance.py -v --benchmark-only

# Save results to JSON
pytest test_performance.py --benchmark-json=benchmark_results.json

# Quick run (skip engagement data)
pytest test_performance.py -v -k "not engagement"
```

**Benchmarked Scenarios:**
- Hot sort (rank_score with time decay)
- New sort (chronological)
- Top sort (highest score)
- Pagination (offset=100)
- Large radius queries (15km)
- Multiple campus locations

**Performance Target:** <300ms per query on dev machine

### 2. Haversine Accuracy Tests

Validates distance calculations against known coordinate pairs:

```bash
pytest test_geofence.py -v
```

**Test Cases:**
- Campus-to-campus (Waterloo ↔ Laurier)
- Short distances (<10km)
- Long distances (international)
- Boundary conditions (poles, equator)
- Symmetry validation

### 3. Query Plan Analysis

Inspects SQLite query execution plans:

```bash
pytest test_performance.py::test_query_plan_analysis -v -s
```

Verifies that queries use the correct indexes:
- `idx_hidden_created` for new sort
- `idx_hidden_score` for top/hot sort
- `idx_location` for geospatial filtering

### 4. Performance Target Validation

Pass/fail test for <300ms requirement:

```bash
pytest test_performance.py::test_performance_targets -v
```

## Interpreting Results

### Benchmark Metrics

- **Mean:** Average execution time (primary metric)
- **Median:** Middle value (less affected by outliers)
- **Min/Max:** Range of execution times
- **StdDev:** Consistency measure (lower is better)
- **Rounds:** Number of test iterations

### Performance Targets

| Metric | Target | Status |
|--------|--------|--------|
| Mean query time | <300ms | ✅ or ⚠️ |
| Haversine error | <1% | ✅ |
| Index usage | All queries | ✅ |

### Common Issues

**Slow queries (>300ms):**
- Check index usage in query plan
- Consider rank_score materialization
- Review Haversine optimization

**High variance (large StdDev):**
- System load during testing
- Cold vs. warm cache effects
- Database locking contention

**Index not used:**
- Query pattern doesn't match index
- SQLite optimizer chose table scan
- Index selectivity too low

## Optimization Workflow

1. **Baseline:** Run benchmarks before changes
2. **Modify:** Update indexes or queries
3. **Migrate:** Apply database changes
4. **Benchmark:** Re-run full suite
5. **Compare:** Check improvement in report
6. **Document:** Update test_report.md

## File Structure

```
tests/
├── test_performance.py
├── test_geofence.py
├── test_benchmarks.py
├── test_conf.py

docs/
├── test_report.md               # Generated report
├── benchmarks.md                # This file
└── benchmark_results.json       # Raw benchmark data
```

## Configuration

### Adjust Test Dataset Size

Edit `test_performance.py`:

```python
@pytest.fixture(scope='session')
def seed_posts(app):
    for i in range(5000):  # Change this value
        # ...
```

### Modify Performance Target

Update target in `performance_report.py`:

```python
target_ms = 300  # Adjust threshold
```

### Custom Benchmark Parameters

Pass pytest options:

```bash
# More iterations for accuracy
pytest test_performance.py --benchmark-min-rounds=100

# Fewer rounds for speed
pytest test_performance.py --benchmark-min-rounds=5

# Only specific tests
pytest test_performance.py -k "hot_sort"
```

## Advanced Usage

### Continuous Integration

Add to CI pipeline:

```yaml
# .github/workflows/performance.yml
- name: Run benchmarks
  run: |
    pip install pytest pytest-benchmark faker
    python test_benchmarks.py --quick
    
- name: Check performance targets
  run: pytest test_performance.py::test_performance_targets -v
```

### Compare Before/After

```bash
# Baseline (before optimization)
pytest test_performance.py --benchmark-json=before.json

# Make changes...

# After optimization
pytest test_performance.py --benchmark-json=after.json

# Compare
pytest-benchmark compare before.json after.json
```

### Profile Specific Queries

```python
import cProfile

def test_profile_hot_sort(app, seed_posts):
    with app.app_context():
        cProfile.runctx(
            'get_posts_by_location(43.4723, -80.5449, sort="hot")',
            globals(),
            locals(),
            'hot_sort.prof'
        )
```

## Troubleshooting

### Import Errors

Ensure backend is in Python path:

```python
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
```

### Database Lock Errors

Use separate test database:

```python
'SQLALCHEMY_DATABASE_URI': 'sqlite:///test_performance.db'
```

### Memory Issues with 5k Posts

Reduce dataset or use batching:

```python
db.session.bulk_save_objects(posts, batch_size=500)
```

## References

- [pytest-benchmark docs](https://pytest-benchmark.readthedocs.io/)
- [SQLite EXPLAIN QUERY PLAN](https://www.sqlite.org/eqp.html)
- [Haversine formula](https://en.wikipedia.org/wiki/Haversine_formula)
- User Story US-4.5: End-to-End Testing

---

*Last updated: 2024-12-06*