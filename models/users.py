from config.database import Base
from sqlalchemy import Column, Integer, String, UUID


class User(Base):
    __tablename__ = "users"

    id = Column(UUID, primary_key=True, index=True)
    email = Column(String(255),  nullable=False)
    username = Column(String,  nullable=False)
    password = Column(String,  nullable=False)
