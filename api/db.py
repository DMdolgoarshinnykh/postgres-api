from sqlmodel import Session, create_engine
import psycopg

import conf

engine = create_engine(conf.DATABASE_URL, pool_pre_ping=True)


def get_session():
    with Session(engine) as session:
        yield session
