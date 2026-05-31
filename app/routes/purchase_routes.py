from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from app.database import get_db
from app.auth import is_authenticated
from app.models import Product, Purchase

router = APIRouter()


class ProductSchema(BaseModel):
    name: str
    rate: float
    stock: int


class PurchaseSchema(BaseModel):
    product_id: Optional[int] = None
    product_name: str
    quantity: int
    rate: float
    supplier: str
    date: str


@router.get("/purchase")
def purchase_page(request: Request):
    if not is_authenticated(request):
        return RedirectResponse(url="/", status_code=303)
    with open("app/html/purchase.html", "r") as file:
        return HTMLResponse(file.read())


@router.get("/api/products")
def get_products(request: Request, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Unauthorized")
    return db.query(Product).order_by(Product.name.asc()).all()


@router.post("/api/products")
def create_product(request: Request, product_data: ProductSchema, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Unauthorized")

    existing = db.query(Product).filter(Product.name.ilike(product_data.name)).first()
    if existing:
        raise HTTPException(status_code=400, detail="Product with this name already exists")

    product = Product(
        name=product_data.name,
        rate=product_data.rate,
        stock=product_data.stock
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.put("/api/products/{product_id}")
def update_product(request: Request, product_id: int, product_data: ProductSchema, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Unauthorized")
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    product.name = product_data.name
    product.rate = product_data.rate
    product.stock = product_data.stock
    db.commit()
    db.refresh(product)
    return product


@router.delete("/api/products/{product_id}")
def delete_product(request: Request, product_id: int, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Unauthorized")
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(product)
    db.commit()
    return {"message": "Product deleted successfully"}


@router.get("/api/purchases")
def get_purchases(request: Request, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Unauthorized")
    return db.query(Purchase).order_by(Purchase.id.desc()).all()


@router.post("/api/purchases")
def create_purchase(request: Request, purchase_data: PurchaseSchema, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Unauthorized")

    product = None
    if purchase_data.product_id:
        product = db.query(Product).filter(Product.id == purchase_data.product_id).first()
    else:
        product = db.query(Product).filter(Product.name.ilike(purchase_data.product_name)).first()

    if not product:
        product = Product(
            name=purchase_data.product_name,
            rate=round(purchase_data.rate * 1.25, 2),  # Default 25% markup retail rate
            stock=purchase_data.quantity
        )
        db.add(product)
        db.flush()
    else:
        product.stock += purchase_data.quantity

    purchase = Purchase(
        product_id=product.id,
        product_name=product.name,
        quantity=purchase_data.quantity,
        rate=purchase_data.rate,
        supplier=purchase_data.supplier,
        date=purchase_data.date
    )
    db.add(purchase)
    db.commit()
    db.refresh(purchase)
    return purchase
