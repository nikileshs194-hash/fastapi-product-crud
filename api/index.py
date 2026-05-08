from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models import Product
from database import session, engine
import database_models
from sqlalchemy.orm import Session


app = FastAPI()

import os
from dotenv import load_dotenv

load_dotenv()

allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

database_models.Base.metadata.create_all(bind=engine)


@app.get("/")
def greet():
    return "Hello, World!"


products = [
    Product(
        id=1,
        name="Laptop",
        description="High-performance laptop",
        price=999.99,
        quantity=10,
    ),
    Product(
        id=2,
        name="Smartphone",
        description="Latest model smartphone",
        price=499.99,
        quantity=20,
    ),
    Product(
        id=3,
        name="Headphones",
        description="Noise-cancelling headphones",
        price=199.99,
        quantity=15,
    ),
    Product(
        id=4,
        name="Smartwatch",
        description="Feature-rich smartwatch",
        price=299.99,
        quantity=25,
    ),
]


def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()


def init_db():
    db = session()
    count = db.query(database_models.Product).count()
    if count == 0:
        for p in products:
            db.add(database_models.Product(**p.model_dump()))
        db.commit()


init_db()


@app.get("/products")
def get_products(db: Session = Depends(get_db)):
    db_products = db.query(database_models.Product).all()
    return db_products


@app.get("/products/{product_id}")
def get_product(product_id: int, db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == product_id).first()
    if db_product:
        return db_product
    return {"message": "Product not found"}


@app.post("/products")
def create_product(new_product: Product, db: Session = Depends(get_db)):
    db.add(database_models.Product(**new_product.model_dump()))
    db.commit()
    return new_product


@app.put("/products/{product_id}")
def update_product(product_id: int, updated_product: Product, db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == product_id).first()
    if db_product:
        db_product.name = updated_product.name
        db_product.description = updated_product.description
        db_product.price = updated_product.price
        db_product.quantity = updated_product.quantity
        db.commit()
        return "product updated successfully"
    else:
        return {"message": "Product not found"}


@app.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == product_id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
        return "product deleted successfully"
    else:
        return {"message": "Product not found"}
