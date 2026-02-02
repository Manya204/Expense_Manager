"""
Seed database with test data:
- 5 users (password: pass123)
- 10 groups
- 2-3 expenses in some groups with different split types
"""

import sys
import os
from datetime import date, timedelta
from decimal import Decimal

# Add parent directory to path so imports work
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy.orm import Session
from app.db.session import SessionLocal, engine
from app.db.base import Base
from app.models.user import User
from app.models.group import Group
from app.models.group_member import GroupMember
from app.models.expense import Expense, SplitTypeEnum
from app.models.expense_split import ExpenseSplit
from app.services.user_service import hash_password

# Create tables if they don't exist
Base.metadata.create_all(bind=engine)


def seed_database():
    """Populate database with test data."""
    db = SessionLocal()
    
    try:
        # Clear existing data (optional - comment out to preserve data)
        print("Clearing existing data...")
        db.query(ExpenseSplit).delete()
        db.query(Expense).delete()
        db.query(GroupMember).delete()
        db.query(Group).delete()
        db.query(User).delete()
        db.commit()
        
        # ===== CREATE 5 USERS =====
        print("\n📝 Creating 5 users...")
        users = []
        user_data = [
            ("alice@example.com", "Alice Johnson"),
            ("bob@example.com", "Bob Smith"),
            ("charlie@example.com", "Charlie Brown"),
            ("diana@example.com", "Diana Lee"),
            ("eve@example.com", "Eve Wilson"),
        ]
        
        for email, name in user_data:
            user = User(
                user_name=name,
                user_email=email,
                password_hash=hash_password("pass123"),
            )
            db.add(user)
            users.append(user)
        
        db.commit()
        print(f"✅ Created {len(users)} users")
        for u in users:
            print(f"   - {u.user_name} ({u.user_email})")
        
        # ===== CREATE 10 GROUPS =====
        print("\n📝 Creating 10 groups...")
        groups = []
        group_names = [
            "Office Lunch Group",
            "Weekend Trip",
            "Movie Night",
            "Gym Partnership",
            "Apartment Mates",
            "Project Team",
            "Birthday Bash",
            "Concert Friends",
            "Road Trip Squad",
            "Study Group",
        ]
        
        for i, group_name in enumerate(group_names):
            group = Group(
                group_name=group_name,
                description=f"Group for {group_name.lower()}",
                created_by=users[i % len(users)].id,
            )
            db.add(group)
            groups.append(group)
        
        db.commit()
        print(f"✅ Created {len(groups)} groups")
        for g in groups:
            print(f"   - {g.group_name} (created by {g.created_by})")
        
        # ===== ADD MEMBERS TO GROUPS =====
        print("\n📝 Adding members to groups...")
        for group in groups:
            # Add 2-3 random members to each group
            num_members = (hash(group.id) % 2) + 2  # 2 or 3 members
            for j in range(num_members):
                user = users[(group.id + j) % len(users)]
                member = GroupMember(group_id=group.id, user_id=user.id)
                db.add(member)
        
        db.commit()
        print(f"✅ Added members to all groups")
        
        # ===== CREATE EXPENSES WITH DIFFERENT SPLITS =====
        print("\n📝 Creating expenses with different split types...")
        
        expense_configs = [
            {
                "group_idx": 0,
                "paid_by_idx": 0,
                "description": "Office lunch - Pizza",
                "amount": Decimal("60.00"),
                "split_type": SplitTypeEnum.equal,
                "days_ago": 5,
            },
            {
                "group_idx": 0,
                "paid_by_idx": 1,
                "description": "Coffee for team",
                "amount": Decimal("45.00"),
                "split_type": SplitTypeEnum.equal,
                "days_ago": 3,
            },
            {
                "group_idx": 1,
                "paid_by_idx": 2,
                "description": "Weekend hotel booking",
                "amount": Decimal("300.00"),
                "split_type": SplitTypeEnum.equal,
                "days_ago": 7,
            },
            {
                "group_idx": 1,
                "paid_by_idx": 0,
                "description": "Travel gas",
                "amount": Decimal("80.00"),
                "split_type": SplitTypeEnum.custom,
                "days_ago": 2,
                "custom_splits": {1: 30, 2: 50},  # user indices and amounts
            },
            {
                "group_idx": 2,
                "paid_by_idx": 3,
                "description": "Movie tickets",
                "amount": Decimal("100.00"),
                "split_type": SplitTypeEnum.percentage,
                "days_ago": 1,
                "percentages": {3: 50, 4: 50},  # user indices and percentages
            },
            {
                "group_idx": 4,
                "paid_by_idx": 0,
                "description": "Apartment utilities",
                "amount": Decimal("120.00"),
                "split_type": SplitTypeEnum.equal,
                "days_ago": 10,
            },
        ]
        
        for config in expense_configs:
            group = groups[config["group_idx"]]
            paid_by_user = users[config["paid_by_idx"]]
            expense_date = date.today() - timedelta(days=config["days_ago"])
            
            expense = Expense(
                group_id=group.id,
                paid_by=paid_by_user.id,
                description=config["description"],
                amount=config["amount"],
                split_type=config["split_type"],
                expense_date=expense_date,
            )
            db.add(expense)
            db.flush()  # Get the expense ID
            
            # Create splits based on split type
            group_members = [m.user_id for m in db.query(GroupMember).filter(GroupMember.group_id == group.id).all()]
            
            if config["split_type"] == SplitTypeEnum.equal:
                # Equal split among all group members
                per_person = config["amount"] / len(group_members)
                for member_id in group_members:
                    split = ExpenseSplit(
                        expense_id=expense.id,
                        user_id=member_id,
                        amount_owed=per_person,
                    )
                    db.add(split)
            
            elif config["split_type"] == SplitTypeEnum.custom:
                # Custom splits
                custom_splits = config.get("custom_splits", {})
                for member_id in group_members:
                    amount = Decimal(str(custom_splits.get(member_id, 0)))
                    if amount > 0:
                        split = ExpenseSplit(
                            expense_id=expense.id,
                            user_id=users[member_id].id,
                            amount_owed=amount,
                        )
                        db.add(split)
            
            elif config["split_type"] == SplitTypeEnum.percentage:
                # Percentage splits
                percentages = config.get("percentages", {})
                for member_idx, percentage in percentages.items():
                    amount = config["amount"] * Decimal(percentage) / Decimal(100)
                    split = ExpenseSplit(
                        expense_id=expense.id,
                        user_id=users[member_idx].id,
                        amount_owed=amount,
                    )
                    db.add(split)
        
        db.commit()
        print(f"✅ Created {len(expense_configs)} expenses with various split types")
        
        # ===== SUMMARY =====
        print("\n" + "=" * 60)
        print("✨ DATABASE SEEDING COMPLETE!")
        print("=" * 60)
        print(f"✅ {len(users)} users created")
        print(f"✅ {len(groups)} groups created")
        print(f"✅ {len(expense_configs)} expenses created with splits")
        print("\n🔐 All users password: pass123")
        print("\n📊 User credentials:")
        for email, name in user_data:
            print(f"   Email: {email}")
        print("\n" + "=" * 60)
        
    except Exception as e:
        print(f"❌ Error during seeding: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
