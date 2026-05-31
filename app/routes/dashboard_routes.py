from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import is_authenticated
from app.models import Patient, Product, Sale

router = APIRouter()


@router.get("/dashboard")
def dashboard_page(request: Request):
    if not is_authenticated(request):
        return RedirectResponse(url="/", status_code=303)
    with open("app/html/dashboard.html", "r") as file:
        return HTMLResponse(file.read())


@router.get("/api/dashboard/stats")
def get_dashboard_stats(request: Request, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        return {"error": "Unauthorized"}

    # Total Sales
    sales = db.query(Sale).all()
    total_sales = sum(s.net_amount for s in sales)

    # Total Patients
    total_patients = db.query(Patient).count()

    # Low Stock Items (Stock < 10)
    low_stock_products = db.query(Product).filter(Product.stock < 10).all()
    low_stock_count = len(low_stock_products)

    # Recent Sales (last 5)
    recent_sales_list = db.query(Sale).order_by(Sale.id.desc()).limit(5).all()
    recent_sales = []
    for s in recent_sales_list:
        recent_sales.append({
            "id": s.id,
            "patient_name": s.patient_name,
            "doctor_name": s.doctor_name,
            "total": s.total,
            "discount": s.discount,
            "net_amount": s.net_amount
        })

    low_stock_list = []
    for p in low_stock_products:
        low_stock_list.append({
            "id": p.id,
            "name": p.name,
            "rate": p.rate,
            "stock": p.stock
        })

    return {
        "total_sales": round(total_sales, 2),
        "total_patients": total_patients,
        "low_stock_count": low_stock_count,
        "recent_sales": recent_sales,
        "low_stock_products": low_stock_list
    }
