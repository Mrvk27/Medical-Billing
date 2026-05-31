from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import date
from app.database import get_db
from app.auth import is_authenticated
from app.models import Product, Sale, SaleItem

router = APIRouter()


class SaleItemInputSchema(BaseModel):
    product_id: int
    quantity: int


class SaleInputSchema(BaseModel):
    patient_name: str
    doctor_name: str
    discount: float
    items: List[SaleItemInputSchema]
    date: Optional[str] = None



@router.get("/sales")
def sales_page(request: Request):
    if not is_authenticated(request):
        return RedirectResponse(url="/", status_code=303)
    with open("app/html/sales.html", "r") as file:
        return HTMLResponse(file.read())


@router.get("/bill")
def bill_page(request: Request, id: int = None):
    if not is_authenticated(request):
        return RedirectResponse(url="/", status_code=303)
    with open("app/html/bill.html", "r") as file:
        return HTMLResponse(file.read())


@router.get("/api/sales")
def get_sales(request: Request, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Unauthorized")
    return db.query(Sale).order_by(Sale.id.desc()).all()


@router.get("/api/sales/{sale_id}")
def get_sale_details(request: Request, sale_id: int, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Unauthorized")
    sale = db.query(Sale).filter(Sale.id == sale_id).first()
    if not sale:
        raise HTTPException(status_code=404, detail="Sale not found")

    items = []
    for item in sale.items:
        items.append({
            "id": item.id,
            "product_id": item.product_id,
            "product_name": item.product_name,
            "quantity": item.quantity,
            "rate": item.rate,
            "amount": item.amount
        })

    return {
        "id": sale.id,
        "patient_name": sale.patient_name,
        "doctor_name": sale.doctor_name,
        "total": sale.total,
        "discount": sale.discount,
        "net_amount": sale.net_amount,
        "items": items
    }


@router.post("/api/sales")
def create_sale(request: Request, sale_data: SaleInputSchema, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Unauthorized")

    if not sale_data.items:
        raise HTTPException(status_code=400, detail="Cannot create sale with empty items list")

    subtotal = 0.0
    products_to_update = []

    for item in sale_data.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"Product with ID {item.product_id} not found")

        if product.stock < item.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for product '{product.name}'. Available: {product.stock}, Requested: {item.quantity}"
            )

        item_amount = product.rate * item.quantity
        subtotal += item_amount
        products_to_update.append((product, item.quantity, product.rate, item_amount))

    net_amount = max(0.0, subtotal - sale_data.discount)
    sale_date = sale_data.date or date.today().isoformat()

    sale = Sale(
        patient_name=sale_data.patient_name,
        doctor_name=sale_data.doctor_name,
        total=round(subtotal, 2),
        discount=round(sale_data.discount, 2),
        net_amount=round(net_amount, 2),
        date=sale_date
    )
    db.add(sale)

    db.flush()  # Retrieve sale.id

    for product, qty, rate, amount in products_to_update:
        product.stock -= qty
        sale_item = SaleItem(
            sale_id=sale.id,
            product_id=product.id,
            product_name=product.name,
            quantity=qty,
            rate=rate,
            amount=round(amount, 2)
        )
        db.add(sale_item)

    db.commit()
    db.refresh(sale)
    return {"sale_id": sale.id}
