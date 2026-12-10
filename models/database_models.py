from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, Float

Base = declarative_base()

class Product(Base):
    __tablename__ = "products"

    # Define the columns
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String, index=True, default="")
    price = Column(Float)
    quantity = Column(Integer, default=0)

    def __init__(self, name: str, price: float, description: str = "", quantity: int = 0, id: int = None):
        self.id = id
        self.name = name
        self.price = price
        self.description = description
        self.quantity = quantity

    # Method: Convert the object to JSON / dictionary representation
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "price": self.price,
            "quantity": self.quantity
        }