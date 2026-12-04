from sqlalchemy.orm import DeclarativeBase
#We import SQLAlchemy's base class for declarative ORM models.It provides the functionality required to map Python classes to database tables.

#Think of DeclarativeBase as the foundation and Base as our project's common parent class.All our database models will inherit from Base.
class Base(DeclarativeBase):
    pass