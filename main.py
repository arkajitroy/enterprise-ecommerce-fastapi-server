from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from config.db_config import get_db_instance, engine
from models.database_models import Product, Base
from utils.db_seed import seed_database

# Creating FastAPI instance
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # production frontend
        "http://localhost:5173",  # Vite dev server
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Create tables on startup
Base.metadata.create_all(bind=engine)

# Seeding endpoint
@app.post("/seed")
def seed_endpoint():
    return seed_database()

# Root Endpoint with function-based view
@app.get("/")
def read_root():
    return {"message": "Welcome to the FastAPI app!"}

# Route: Get all products
@app.get("/products")
def get_products(db: Session = Depends(get_db_instance)):
    products = db.query(Product).all()
    # Sample product data
    return {"products": [product.to_dict() for product in products]}

# Route: Get a product by ID
@app.get("/products/{product_id}")
def get_product(product_id: int, db: Session = Depends(get_db_instance)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if product:
        return {"product": product.to_dict()}
    else:
        return {"error": "Product not found"}, 404

# Route: Create a new product
@app.post("/products")
def create_product(product: dict, db: Session = Depends(get_db_instance)):
    new_product = Product(**product)
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return {"message": "Product created successfully", "product": new_product.to_dict()}

# Route: Update a product by ID
@app.put("/products/{product_id}")
def update_product(product_id: int, product: dict, db: Session = Depends(get_db_instance)):
    existing_product = db.query(Product).filter(Product.id == product_id).first()
    if existing_product:
        for key, value in product.items():
            setattr(existing_product, key, value)
        db.commit()
        db.refresh(existing_product)
        return {"message": "Product updated successfully", "product": existing_product.to_dict()}
    else:
        return {"error": "Product not found"}, 404

# Route: Delete a product by ID
@app.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db_instance)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if product:
        db.delete(product)
        db.commit()
        return {"message": "Product deleted successfully"}
    else:
        return {"error": "Product not found"}, 404
