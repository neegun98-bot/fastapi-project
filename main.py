from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class Product(BaseModel):
    id: int
    name: str
    price: float
    category: str
    description: Optional[str] = None
    created_at: datetime = datetime.now()

class ProductCreate(BaseModel):
    name: str
    price: float
    category: str
    description: Optional[str] = None

products_db = [
    Product(id=1, name="Смартфон", price=50000, category="Электроника", description="Мощный смартфон"),
    Product(id=2, name="Ноутбук", price=75000, category="Электроника", description="Профессиональный ноутбук"),
    Product(id=3, name="Книга", price=1200, category="Книги", description="Классический роман"),
]

next_id = len(products_db) + 1

app = FastAPI(title="FastAPI Каталог", version="1.0.0")
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_root():
    return {"message": "Hello, FastAPI!", "docs": "/docs"}

@app.get("/products", response_model=List[Product])
async def get_products():
    return products_db

@app.get("/products/{product_id}", response_model=Product)
async def get_product(product_id: int):
    product = next((p for p in products_db if p.id == product_id), None)
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")
    return product

@app.post("/products", response_model=Product, status_code=201)
async def create_product(product: ProductCreate):
    global next_id
    new_product = Product(
        id=next_id,
        name=product.name,
        price=product.price,
        category=product.category,
        description=product.description
    )
    products_db.append(new_product)
    next_id += 1
    return new_product

@app.delete("/products/{product_id}")
async def delete_product(product_id: int):
    global products_db
    product = next((p for p in products_db if p.id == product_id), None)
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")
    products_db = [p for p in products_db if p.id != product_id]
    return {"message": "Товар удалён"}

@app.get("/health")
async def health_check():
    return {"status": "ok", "timestamp": datetime.now().isoformat()}
