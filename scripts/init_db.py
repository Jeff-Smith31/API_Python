"""
Initialize and seed the database with sample data.
Run: python -m scripts.init_db
"""
from sqlalchemy.orm import Session

from app.database import Base, engine, SessionLocal
from app.models import User, Item
from app.security import get_password_hash


SAMPLE_USERS = [
    {
        "email": "admin@example.com",
        "full_name": "Admin User",
        "password": "AdminPass123!",
        "is_admin": True,
        "is_active": True,
    },
    {
        "email": "alice@example.com",
        "full_name": "Alice Anderson",
        "password": "AlicePass123!",
        "is_admin": False,
        "is_active": True,
    },
    {
        "email": "bob@example.com",
        "full_name": "Bob Brown",
        "password": "BobPass123!",
        "is_admin": False,
        "is_active": True,
    },
]

SAMPLE_ITEMS = [
    {"title": "First Item", "description": "This is the first sample item.", "owner_email": "alice@example.com"},
    {"title": "Second Item", "description": "This is the second sample item.", "owner_email": "alice@example.com"},
    {"title": "Admin Note", "description": "An item created by the admin.", "owner_email": "admin@example.com"},
]


def main():
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        # Create users if not exist
        email_to_user = {}
        for u in SAMPLE_USERS:
            user = db.query(User).filter(User.email == u["email"]).first()
            if not user:
                user = User(
                    email=u["email"],
                    full_name=u["full_name"],
                    hashed_password=get_password_hash(u["password"]),
                    is_admin=u["is_admin"],
                    is_active=u["is_active"],
                )
                db.add(user)
                db.flush()  # get ID
            email_to_user[u["email"]] = user

        # Create items if not exist
        for it in SAMPLE_ITEMS:
            owner = email_to_user[it["owner_email"]]
            exists = (
                db.query(Item)
                .filter(Item.title == it["title"], Item.owner_id == owner.id)
                .first()
            )
            if not exists:
                item = Item(title=it["title"], description=it["description"], owner_id=owner.id)
                db.add(item)

        db.commit()
        print("Database initialized and sample data inserted.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
