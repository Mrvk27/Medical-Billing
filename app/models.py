from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True)
    password = Column(String)


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    address = Column(String)
    phone = Column(String)


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    rate = Column(Float)
    stock = Column(Integer)


class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True)
    patient_name = Column(String)
    doctor_name = Column(String)
    total = Column(Float)
    discount = Column(Float)
    net_amount = Column(Float)
    date = Column(String)  # stored as YYYY-MM-DD

    items = relationship("SaleItem", back_populates="sale", cascade="all, delete-orphan")



class SaleItem(Base):
    __tablename__ = "sale_items"

    id = Column(Integer, primary_key=True)
    sale_id = Column(Integer, ForeignKey("sales.id", ondelete="CASCADE"))
    product_id = Column(Integer, ForeignKey("products.id", ondelete="SET NULL"), nullable=True)
    product_name = Column(String)
    quantity = Column(Integer)
    rate = Column(Float)
    amount = Column(Float)

    sale = relationship("Sale", back_populates="items")


class Purchase(Base):
    __tablename__ = "purchases"

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="SET NULL"), nullable=True)
    product_name = Column(String)
    quantity = Column(Integer)
    rate = Column(Float)
    supplier = Column(String)
    date = Column(String)