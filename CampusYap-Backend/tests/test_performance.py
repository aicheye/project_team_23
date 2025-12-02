"""
Performance benchmarking tests for CampusYap feed queries
Generates 5k mock posts and benchmarks feed query performance

Usage:
    pytest test_performance.py -v --benchmark-only
    pytest test_performance.py --benchmark-json=benchmark_results.json
"""

import pytest
import time
import json
from datetime import datetime, timezone, timedelta
from faker import Faker
import sys
import os
import random

# Add backend directory to path (adjust based on your structure)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.app import create_app
from src.models import db, Post, Reply, Vote
from src.services import get_posts_by_location, _sha256_hash
import uuid


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture(scope='session')
def app():
    """Create Flask app with test configuration"""
    # Import here to avoid circular imports
    app = create_app()
    
    # Override config for testing (use existing MySQL database)
    app.config['TESTING'] = True
    
    with app.app_context():
        # Don't create tables - use existing database
        # db.create_all()  # Commented out - tables already exist
        yield app
        db.session.remove()
        # Don't drop tables - preserve existing data
        # db.drop_all()  # Commented out


@pytest.fixture(scope='session')
def client(app):
    """Create test client"""
    return app.test_client()


@pytest.fixture(scope='session')
def seed_posts(app):
    """
    Generate 5k posts with realistic campus coordinates
    Includes variety of scores, timestamps, and locations
    
    WARNING: Adds posts to actual database. Cleanup handled by cleanup_test_data fixture.
    """
    with app.app_context():
        # Store start time for cleanup
        test_start_time = datetime.now(timezone.utc)
        
        fake = Faker()
        Faker.seed(42)  # Reproducible results
        
        posts = []
        base_time = datetime.now(timezone.utc)
        
        # Waterloo center: (43.4723, -80.5449)
        # Laurier center: (43.4747, -80.5255)
        
        for i in range(5000):
            # Distribute posts around both campuses
            if i % 2 == 0:
                # Waterloo posts
                lat = 43.4723 + fake.pyfloat(min_value=-0.08, max_value=0.08)
                lon = -80.5449 + fake.pyfloat(min_value=-0.08, max_value=0.08)
            else:
                # Laurier posts
                lat = 43.4747 + fake.pyfloat(min_value=-0.08, max_value=0.08)
                lon = -80.5255 + fake.pyfloat(min_value=-0.08, max_value=0.08)
            
            # Vary timestamps (last 7 days)
            hours_ago = fake.random_int(min=0, max=168)
            created_at = base_time - timedelta(hours=hours_ago)
            
            # Vary scores (normal distribution around 0)
            # Use random.gauss instead of fake.pynormal
            score = int(random.gauss(0, 10))
            score = max(-50, min(50, score))  # Clamp to reasonable range
            
            post = Post(
                id=uuid.uuid4(),
                anon_id=_sha256_hash(f"test_user_{i % 100}"),  # Mark as test data
                content=f"[TEST] {fake.sentence(nb_words=10)}",  # Mark content as test
                latitude=round(lat, 2),
                longitude=round(lon, 2),
                score=score,
                flag_count=0,
                hidden=False,
                created_at=created_at,
                updated_at=created_at
            )
            posts.append(post)
        
        db.session.bulk_save_objects(posts)
        db.session.commit()
        
        print(f"\n✓ Seeded {len(posts)} mock posts (marked with [TEST] prefix)")
        
        # Store test start time in app config for cleanup
        app.config['TEST_START_TIME'] = test_start_time
        
        return posts


@pytest.fixture(scope='session', autouse=True)
def cleanup_test_data(app):
    """
    Automatically cleanup test data after all tests complete.
    Removes all posts, replies, and votes marked with [TEST] prefix.
    """
    yield  # Tests run here
    
    # Cleanup after all tests
    with app.app_context():
        try:
            # Delete test replies first (due to foreign keys)
            deleted_replies = Reply.query.filter(Reply.content.like('[TEST]%')).delete(synchronize_session=False)
            
            # Delete test posts (CASCADE will handle remaining votes/replies)
            deleted_posts = Post.query.filter(Post.content.like('[TEST]%')).delete(synchronize_session=False)
            
            db.session.commit()
            print(f"\n✓ Cleaned up {deleted_posts} test posts and {deleted_replies} test replies from database")
        except Exception as e:
            print(f"\n⚠️  Cleanup failed: {e}")
            db.session.rollback()


@pytest.fixture(scope='session')
def seed_engagement(app, seed_posts):
    """
    Add replies and votes to create realistic engagement patterns
    Uses [TEST] prefix for cleanup identification
    """
    with app.app_context():
        fake = Faker()
        Faker.seed(43)
        
        # Get all test post IDs (first 1000 for performance)
        post_ids = [p.id for p in seed_posts[:1000]]
        
        replies = []
        votes = []
        
        for post_id in post_ids:
            # 30% chance of replies (0-5 replies per post)
            if fake.boolean(chance_of_getting_true=30):
                num_replies = fake.random_int(min=1, max=5)
                for _ in range(num_replies):
                    reply = Reply(
                        id=uuid.uuid4(),
                        post_id=post_id,
                        anon_id=_sha256_hash(f"test_replier_{fake.random_int(0, 200)}"),
                        content=f"[TEST] {fake.sentence()}",  # Mark as test
                        created_at=datetime.now(timezone.utc)
                    )
                    replies.append(reply)
            
            # 60% chance of votes (1-10 votes per post)
            if fake.boolean(chance_of_getting_true=60):
                num_votes = fake.random_int(min=1, max=10)
                for j in range(num_votes):
                    vote = Vote(
                        id=uuid.uuid4(),
                        post_id=post_id,
                        anon_id=_sha256_hash(f"test_voter_{j}_{post_id}"),
                        vote_type=fake.boolean(),
                        created_at=datetime.now(timezone.utc)
                    )
                    votes.append(vote)
        
        db.session.bulk_save_objects(replies)
        db.session.bulk_save_objects(votes)
        db.session.commit()
        
        print(f"✓ Added {len(replies)} test replies and {len(votes)} test votes")


# ============================================================================
# BENCHMARK TESTS
# ============================================================================

def test_feed_query_hot_sort(benchmark, app, seed_posts, seed_engagement):
    """Benchmark feed query with 'hot' sorting (rank_score)"""
    with app.app_context():
        result = benchmark(
            get_posts_by_location,
            user_lat=43.4723,
            user_lon=-80.5449,
            radius_km=10,
            sort='hot',
            limit=20,
            offset=0
        )
        assert len(result) == 20
        assert result[0].rank_score >= result[-1].rank_score


def test_feed_query_new_sort(benchmark, app, seed_posts, seed_engagement):
    """Benchmark feed query with 'new' sorting (created_at DESC)"""
    with app.app_context():
        result = benchmark(
            get_posts_by_location,
            user_lat=43.4723,
            user_lon=-80.5449,
            radius_km=10,
            sort='new',
            limit=20,
            offset=0
        )
        assert len(result) == 20
        assert result[0].created_at >= result[-1].created_at


def test_feed_query_top_sort(benchmark, app, seed_posts, seed_engagement):
    """Benchmark feed query with 'top' sorting (score DESC)"""
    with app.app_context():
        result = benchmark(
            get_posts_by_location,
            user_lat=43.4723,
            user_lon=-80.5449,
            radius_km=10,
            sort='top',
            limit=20,
            offset=0
        )
        assert len(result) == 20
        assert result[0].score >= result[-1].score


def test_feed_query_pagination(benchmark, app, seed_posts, seed_engagement):
    """Benchmark feed query with pagination (offset=100)"""
    with app.app_context():
        result = benchmark(
            get_posts_by_location,
            user_lat=43.4723,
            user_lon=-80.5449,
            radius_km=10,
            sort='hot',
            limit=20,
            offset=100
        )
        assert len(result) == 20


def test_feed_query_large_radius(benchmark, app, seed_posts, seed_engagement):
    """Benchmark with larger radius (includes more posts in calculation)"""
    with app.app_context():
        result = benchmark(
            get_posts_by_location,
            user_lat=43.4723,
            user_lon=-80.5449,
            radius_km=15,
            sort='hot',
            limit=20,
            offset=0
        )
        assert len(result) > 0


def test_feed_query_laurier_location(benchmark, app, seed_posts, seed_engagement):
    """Benchmark from Laurier campus location"""
    with app.app_context():
        result = benchmark(
            get_posts_by_location,
            user_lat=43.4747,
            user_lon=-80.5255,
            radius_km=10,
            sort='hot',
            limit=20,
            offset=0
        )
        assert len(result) == 20


# ============================================================================
# PERFORMANCE VALIDATION
# ============================================================================

def test_performance_targets(app, seed_posts, seed_engagement):
    """
    Validate that feed queries meet <300ms performance target
    This is not a benchmark, but a pass/fail test
    """
    with app.app_context():
        test_cases = [
            ('hot', 43.4723, -80.5449),
            ('new', 43.4723, -80.5449),
            ('top', 43.4723, -80.5449),
            ('hot', 43.4747, -80.5255),
        ]
        
        results = []
        
        for sort_type, lat, lon in test_cases:
            start = time.perf_counter()
            posts = get_posts_by_location(lat, lon, sort=sort_type, limit=20)
            elapsed_ms = (time.perf_counter() - start) * 1000
            
            results.append({
                'sort': sort_type,
                'location': f'({lat}, {lon})',
                'elapsed_ms': round(elapsed_ms, 2),
                'passed': elapsed_ms < 300
            })
            
            assert elapsed_ms < 300, f"{sort_type} sort took {elapsed_ms:.2f}ms (target: <300ms)"
        
        # Print summary
        print("\n" + "="*60)
        print("PERFORMANCE TARGET VALIDATION (<300ms)")
        print("="*60)
        for r in results:
            status = "✓ PASS" if r['passed'] else "✗ FAIL"
            print(f"{status} | {r['sort']:6s} @ {r['location']:20s} | {r['elapsed_ms']:6.2f}ms")
        print("="*60 + "\n")


# ============================================================================
# QUERY PLAN ANALYSIS
# ============================================================================

def test_query_plan_analysis(app, seed_posts):
    """
    Run EXPLAIN on feed queries to verify index usage (MySQL version)
    """
    with app.app_context():
        from sqlalchemy import text
        
        queries = {
            'hot_sort': """
                SELECT * FROM posts 
                WHERE hidden = 0 
                ORDER BY (score - (0.1 * (UNIX_TIMESTAMP(NOW()) - UNIX_TIMESTAMP(created_at)) / 3600)) DESC
                LIMIT 20
            """,
            'new_sort': """
                SELECT * FROM posts
                WHERE hidden = 0
                ORDER BY created_at DESC
                LIMIT 20
            """,
            'top_sort': """
                SELECT * FROM posts
                WHERE hidden = 0
                ORDER BY score DESC, created_at DESC
                LIMIT 20
            """
        }
        
        print("\n" + "="*60)
        print("QUERY PLAN ANALYSIS (Index Usage)")
        print("="*60)
        
        for query_name, query_sql in queries.items():
            print(f"\n{query_name.upper()}:")
            # MySQL uses EXPLAIN (not EXPLAIN QUERY PLAN)
            result = db.session.execute(text(f"EXPLAIN {query_sql}"))
            for row in result:
                # MySQL EXPLAIN returns different columns than SQLite
                # Key columns: table, type, possible_keys, key, rows
                print(f"  Table: {row.table}, Type: {row.type}, Key: {row.key}, Rows: {row.rows}")
        
        print("="*60 + "\n")


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--benchmark-only', '--benchmark-json=benchmark_results.json'])