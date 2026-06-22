from app.db.base import Base
from app.db.session import engine
from app.models import schema  # noqa: F401


def init_db():
    Base.metadata.create_all(bind=engine)
    print("Database tables initialized.")


if __name__ == "__main__":
    init_db()
