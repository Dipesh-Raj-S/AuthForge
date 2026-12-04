from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import settings

#database engine
#settings.database_url tells SQLAlchemy how to connect to PostgreSQL.
#SQLAlchemy maintains a pool of reusable database connections.
#Sometimes a connection becomes stale or gets disconnected.
#pool_pre_ping=True checks a connection before using it and helps avoid using a dead connection.

engine=create_engine(settings.database_url,pool_pre_ping=True)

#database session factory 
#we create a new Session whenever an API request comes in?We use something called sessionmaker.
#autocommit=False	Transactions aren't automatically committed
#autoflush=False	Pending changes aren't automatically flushed before queries
SessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)

def get_db():
    db=SessionLocal()
    try:
        yield db #Unlike return, yield temporarily hands the session to FastAPI while keeping the function available for cleanup.
                #"FastAPI, here is your database session. Use it for the request. When you're finished, come back here."
    finally:
        db.close()