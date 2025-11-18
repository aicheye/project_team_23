"""
Database initialization and migration script
Run this to create tables and seed test data
"""

import sys
import os
from datetime import datetime, timedelta, timezone
import hashlib
from uuid import uuid4

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.app import create_app
from src.models import db, Verification, Post, Reply, Vote, Flag


def hash_id(value):
    """Helper function to hash UUIDs/emails (SHA-256)"""
    return hashlib.sha256(value.encode()).hexdigest()


def init_database():
    """Create all database tables"""
    app = create_app()

    with app.app_context():
        print("🔄 Dropping and recreating database tables...")

        try:
            # DROP ALL TABLES (this deletes everything!)
            db.drop_all()
            print("✅ Old tables dropped")

            # Create fresh tables
            db.create_all()

            print("✅ All tables created successfully!")

            # Show created tables
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            table_names = inspector.get_table_names()
            print(f"📋 Tables: {table_names}")

        except Exception as e:
            print(f"❌ Error initializing database: {e}")
            raise


def seed_test_data():
    """Add sample data for testing (5 posts, 10 replies, 3 verifications)"""
    app = create_app()

    with app.app_context():
        print("\n🌱 Seeding test data...")

        try:
            # Sample device IDs (hashed)
            device1 = hash_id("device-uuid-1")
            device2 = hash_id("device-uuid-2")
            device3 = hash_id("device-uuid-3")

            # Sample user IDs (hashed)
            user1 = uuid4()
            user2 = uuid4()
            user3 = uuid4()

            # ========== SEED VERIFICATIONS ==========
            print("\n📧 Seeding verifications...")
            verifications_data = [
                {
                    "email": "test1@uwaterloo.ca",
                    "device_id": device1,
                    "verified": True,
                    "expires_at": datetime.now(timezone.utc) + timedelta(days=1)
                },
                {
                    "email": "test2@mylaurier.ca",
                    "device_id": device2,
                    "verified": True,
                    "expires_at": datetime.now(timezone.utc) + timedelta(days=1)
                },
                {
                    "email": "test3@uwaterloo.ca",
                    "device_id": device3,
                    "verified": False,
                    "token": hash_id("123456"),  # Test token
                    "expires_at": datetime.now(timezone.utc) + timedelta(minutes=15)
                }
            ]

            for ver_data in verifications_data:
                verification = Verification(**ver_data)
                db.session.add(verification)

            db.session.commit()
            print(f"✅ Created {len(verifications_data)} verifications")

            # ========== SEED POSTS ==========
            print("\n📝 Seeding posts...")
            # UWaterloo coordinates: (43.4723, -80.5449)
            # Laurier coordinates: (43.4747, -80.5255)

            posts_data = [
                {
                    "anon_id": str(user1),
                    "content": "Anyone know when the DC library closes today?",
                    "latitude": 43.47,
                    "longitude": -80.54,
                    "score": 5,
                    "created_at": datetime.now(timezone.utc) - timedelta(hours=2)
                },
                {
                    "anon_id": str(user2),
                    "content": "Just saw a goose chase someone near SLC... stay safe out there",
                    "latitude": 43.47,
                    "longitude": -80.55,
                    "score": 12,
                    "created_at": datetime.now(timezone.utc) - timedelta(hours=1)
                },
                {
                    "anon_id": str(user3),
                    "content": "Is the Tim Hortons line always this long?? 😭",
                    "latitude": 43.47,
                    "longitude": -80.53,
                    "score": 8,
                    "created_at": datetime.now(timezone.utc) - timedelta(minutes=30)
                },
                {
                    "anon_id": str(user1),
                    "content": "Looking for study partners for CS 246. DM me!",
                    "latitude": 43.47,
                    "longitude": -80.54,
                    "score": 3,
                    "created_at": datetime.now(timezone.utc) - timedelta(hours=5)
                },
                {
                    "anon_id": str(user2),
                    "content": "Free pizza in MC 3003 right now!",
                    "latitude": 43.47,
                    "longitude": -80.54,
                    "score": 25,
                    "created_at": datetime.now(timezone.utc) - timedelta(minutes=15)
                }
            ]

            posts = []
            for post_data in posts_data:
                post = Post(**post_data)
                db.session.add(post)
                posts.append(post)

            db.session.commit()
            print(f"✅ Created {len(posts)} posts")

            # ========== SEED REPLIES ==========
            print("\n💬 Seeding replies...")
            replies_data = [
                {"post_id": posts[0].id, "anon_id": user2, "content": "I think it closes at 11 PM on weekdays"},
                {"post_id": posts[0].id, "anon_id": user3,
                 "content": "Check the library website, hours change during exams"},

                {"post_id": posts[1].id, "anon_id": user1, "content": "LMAO classic Waterloo experience"},
                {"post_id": posts[1].id, "anon_id": user3, "content": "The geese run this campus fr"},

                {"post_id": posts[2].id, "anon_id": user1, "content": "Always. Go to the one in SLC instead"},
                {"post_id": posts[2].id, "anon_id": user2,
                 "content": "Or just skip coffee and cry in the library like the rest of us"},

                {"post_id": posts[3].id, "anon_id": user2, "content": "I'm down! What topics are you struggling with?"},
                {"post_id": posts[3].id, "anon_id": user3, "content": "Check the class Discord server too"},

                {"post_id": posts[4].id, "anon_id": user1, "content": "On my way!! 🏃"},
                {"post_id": posts[4].id, "anon_id": user3, "content": "Which club is giving out pizza?"},
            ]

            for reply_data in replies_data:
                reply = Reply(**reply_data)
                db.session.add(reply)

            db.session.commit()
            print(f"✅ Created {len(replies_data)} replies")

            # ========== SEED VOTES ==========
            print("\n👍 Seeding votes...")
            votes_data = [
                {"post_id": posts[0].id, "anon_id": user2, "vote_type": 1},
                {"post_id": posts[0].id, "anon_id": user3, "vote_type": 1},
                {"post_id": posts[1].id, "anon_id": user1, "vote_type": 1},
                {"post_id": posts[1].id, "anon_id": user3, "vote_type": 1},
                {"post_id": posts[2].id, "anon_id": user1, "vote_type": 0},
            ]

            for vote_data in votes_data:
                vote = Vote(**vote_data)
                db.session.add(vote)

            db.session.commit()
            print(f"✅ Created {len(votes_data)} votes")

            # ========== SEED FLAGS ==========
            print("\n🚩 Seeding flags...")

            flags_data = [
                {"post_id": posts[2].id, "anon_id": user2},
                {"post_id": posts[3].id, "anon_id": user3},
            ]

            for flag_data in flags_data:
                flag = Flag(**flag_data)
                db.session.add(flag)

            db.session.commit()
            print(f"✅ Created {len(flags_data)} flags")

            print("\n✨ Test data seeded successfully!")
            print(f"   - {len(verifications_data)} verifications")
            print(f"   - {len(posts)} posts")
            print(f"   - {len(replies_data)} replies")
            print(f"   - {len(votes_data)} votes")
            print(f"   - {len(flags_data)} flags")

        except Exception as e:
            db.session.rollback()
            print(f"❌ Error seeding data: {e}")
            raise


if __name__ == "__main__":
    print("=" * 50)
    print("CampusYap Database Initialization")
    print("=" * 50)

    init_database()

    # Seed test data
    seed_choice = input("\n🌱 Seed test data? (y/n): ").lower()
    if seed_choice == 'y':
        seed_test_data()

    print("\n✨ Database setup complete!")
