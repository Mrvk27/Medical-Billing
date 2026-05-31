from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.auth import is_authenticated
from app.models import Product, Sale

router = APIRouter()


@router.get("/reports")
def reports_page(request: Request):
    if not is_authenticated(request):
        return RedirectResponse(url="/", status_code=303)
    with open("app/html/reports.html", "r") as file:
        return HTMLResponse(file.read())


@router.get("/api/reports/sales")
def get_sales_report(
    request: Request,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db)
):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Unauthorized")

    query = db.query(Sale)
    if start_date:
        query = query.filter(Sale.date >= start_date)
    if end_date:
        query = query.filter(Sale.date <= end_date)

    sales = query.order_by(Sale.date.desc(), Sale.id.desc()).all()

    total_revenue = sum(s.net_amount for s in sales)
    total_sales_count = len(sales)

    sales_list = []
    for s in sales:
        sales_list.append({
            "id": s.id,
            "patient_name": s.patient_name,
            "doctor_name": s.doctor_name,
            "total": s.total,
            "discount": s.discount,
            "net_amount": s.net_amount,
            "date": s.date
        })

    return {
        "sales": sales_list,
        "total_revenue": round(total_revenue, 2),
        "total_sales_count": total_sales_count
    }


@router.get("/api/reports/inventory")
def get_inventory_report(request: Request, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Unauthorized")

    products = db.query(Product).order_by(Product.name.asc()).all()

    inventory_items = []
    total_valuation = 0.0
    total_items_count = 0

    for p in products:
        value = p.stock * p.rate
        total_valuation += value
        total_items_count += p.stock
        inventory_items.append({
            "id": p.id,
            "name": p.name,
            "rate": p.rate,
            "stock": p.stock,
            "valuation": round(value, 2)
        })

    return {
        "products": inventory_items,
        "total_valuation": round(total_valuation, 2),
        "total_items_count": total_items_count
    }
