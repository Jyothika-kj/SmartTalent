from sqlalchemy.orm import Session

from app.database import SessionLocal, Base, engine
from app.models import User
from app.auth import hash_password


Base.metadata.create_all(bind=engine)


def create_admin():
    db: Session = SessionLocal()

    try:
        admin_email = "admin@talentengine.com"

        existing_admin = db.query(User).filter(User.email == admin_email).first()

        if existing_admin:
            print("Admin user already exists")
            return

        admin = User(
            name="Admin",
            email=admin_email,
            password_hash=hash_password("admin123"),
            role="ADMIN",
            is_active=True
        )

        db.add(admin)
        db.commit()

        print("Admin user created successfully")
        print("Email: admin@talentengine.com")
        print("Password: admin123")

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()