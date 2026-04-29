#!/usr/bin/env python3
"""
Seed script to populate the Knowledge Factory database with test data.
Creates:
- 1 Admin user
- 1 Technical Lead user
- 1 District (Guntur)
- 1 Batch with 20 interns across different tech stacks
"""

import sys
import uuid
from datetime import date
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from app.db.session import SessionLocal, engine, Base
from app.models.models import Base as ModelBase
from app.models.models import User, UserRole, UserStatus, District, Batch
from app.core.security import hash_password

def seed_database():
    """Create and seed the database with test data."""

    # Create tables
    print("Creating database tables...")
    ModelBase.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # Use ADMIN_EMAIL from env/config so it's not hardcoded
        from app.core.config import settings
        admin_email = settings.ADMIN_EMAIL

        # Check if data already exists
        admin = db.query(User).filter(User.email == admin_email).first()
        if admin:
            print("✓ Test data already exists. Skipping seed.")
            return

        print("Creating test data...")

        # Default password for ALL users (admin, TL, interns)
        DEFAULT_PW = settings.DEFAULT_USER_PASSWORD or "pass@123"
        default_hash = hash_password(DEFAULT_PW)

        # Create admin user
        admin = User(
            id=uuid.uuid4(),
            name=settings.ADMIN_NAME,
            email=admin_email,
            password_hash=default_hash,
            role=UserRole.ADMIN,
            status=UserStatus.ACTIVE,
        )
        db.add(admin)
        db.commit()
        print(f"✓ Created admin user ({admin_email} / {DEFAULT_PW})")

        # Create TL user
        tl = User(
            id=uuid.uuid4(),
            name="Technical Lead",
            email="tl@coastalseven.com",
            password_hash=default_hash,
            role=UserRole.TECHNICAL_LEAD,
            status=UserStatus.ACTIVE,
        )
        db.add(tl)
        db.commit()
        print(f"✓ Created TL user (tl@coastalseven.com / {DEFAULT_PW})")

        # Create district
        district = District(id=uuid.uuid4(), name="Guntur")
        db.add(district)
        db.commit()
        print("✓ Created district: Guntur")

        # Create batch
        batch = Batch(
            id=uuid.uuid4(),
            name="Batch-01-Guntur",
            district="Guntur",
            district_id=district.id,
            tech_stack="Mixed",
            start_date=date(2026, 4, 25),
            duration_weeks=8,
            tl_id=tl.id,
        )
        db.add(batch)
        db.commit()
        print("✓ Created batch: Batch-01-Guntur")

        # Create 20 interns with different tech stacks
        tech_stacks = ["Frontend", "Backend", "AI/ML", "Data Science", "Full Stack"]
        interns_per_stack = 4  # 5 stacks * 4 = 20 interns

        for stack_idx, tech_stack in enumerate(tech_stacks):
            for intern_idx in range(interns_per_stack):
                intern_num = stack_idx * interns_per_stack + intern_idx + 1
                intern = User(
                    id=uuid.uuid4(),
                    name=f"Intern {intern_num} ({tech_stack})",
                    email=f"intern{intern_num}@coastalseven.com",
                    password_hash=default_hash,
                    role=UserRole.INTERN,
                    status=UserStatus.ACTIVE,
                    tech_stack=tech_stack,
                    batch_id=batch.id,
                )
                db.add(intern)

        db.commit()
        print(f"✓ Created 20 interns:")
        for stack in tech_stacks:
            print(f"   - 4 x {stack}")

        # Print summary
        print("\n" + "=" * 60)
        print("SEED DATA CREATED SUCCESSFULLY!")
        print("=" * 60)
        print("\nTest Accounts (ALL use the same default password):")
        print(f"  Default password for everyone:  {DEFAULT_PW}")
        print(f"  Admin:    {admin_email}")
        print(f"  TL:       tl@coastalseven.com")
        print(f"  Interns:  intern1@coastalseven.com  ...  intern20@coastalseven.com")
        print("\nBatch Details:")
        print("  Name: Batch-01-Guntur")
        print("  District: Guntur")
        print("  Tech Stacks: Frontend (4), Backend (4), AI/ML (4), Data Science (4), Full Stack (4)")
        print("  Start Date: 2026-04-25")
        print("  Duration: 8 weeks")
        print("=" * 60)

    except Exception as e:
        db.rollback()
        print(f"✗ Error creating seed data: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
