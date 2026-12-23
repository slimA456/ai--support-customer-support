from sqlalchemy import Column, Integer, ForeignKey

from database import Base


class CustomerAccount(Base):

    __tablename__ = "customer_accounts"

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        primary_key=True
    )

    customer_id = Column(
        Integer,
        ForeignKey("customers.id"),
        unique=True,
        nullable=False
    )