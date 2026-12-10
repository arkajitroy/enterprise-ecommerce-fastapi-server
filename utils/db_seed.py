# Database seeding function
from config.db_config import get_db_instance
from models.database_models import Product


def seed_database():
    db = next(get_db_instance())
    
    # Check if data already exists
    existing_count = db.query(Product).count()
    if existing_count > 0:
        db.close()
        return {"message": "Database already seeded", "count": existing_count}
    
    # Sample products data
    sample_products = [
        Product(name="Laptop Pro", price=1299.99, description="High-performance laptop with 16GB RAM", quantity=15),
        Product(name="Wireless Mouse", price=29.99, description="Ergonomic wireless mouse with USB receiver", quantity=50),
        Product(name="Mechanical Keyboard", price=89.99, description="RGB mechanical keyboard for gaming", quantity=30),
        Product(name="4K Monitor", price=399.99, description="27-inch 4K UHD display monitor", quantity=10),
        Product(name="USB-C Hub", price=49.99, description="7-in-1 USB-C docking station", quantity=25),
        Product(name="Wireless Headphones", price=149.99, description="Noise-cancelling Bluetooth headphones", quantity=20),
        Product(name="Portable SSD", price=129.99, description="1TB fast external SSD storage", quantity=40),
        Product(name="Webcam HD", price=59.99, description="1080p HD webcam with microphone", quantity=35),
        Product(name="Phone Stand", price=19.99, description="Adjustable phone stand for desk", quantity=60),
        Product(name="Laptop Stand", price=34.99, description="Aluminum laptop stand for better posture", quantity=45),
    ]
    
    # Add all products to database
    try:
        db.add_all(sample_products)
        db.commit()
        db.close()
        return {"message": "Database seeded successfully", "count": len(sample_products)}
    except Exception as e:
        db.rollback()
        db.close()
        return {"error": str(e)}
