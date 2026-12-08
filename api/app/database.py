import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session

load_dotenv()
engine = create_engine(os.environ["DATABASE_URL"])


class Base(DeclarativeBase):
    pass


# Menyediakan sesi database per request dan menutupnya otomatis setelah selesai
def get_db():
    with Session(engine) as session:
        yield session
