import uvicorn
from app.main import app
from app.db.base import Base
from app.db.session import engine


def main():
    uvicorn.run(app, host="0.0.0.0", port=3000)


if __name__ == "__main__":
    Base.metadata.create_all(engine)
    print("Database tables created.")
    main()
