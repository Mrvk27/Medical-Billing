from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.database import Base, engine

from app.routes import (
    auth_routes,
    dashboard_routes,
    patient_routes,
    sales_routes,
    purchase_routes,
    reports_routes
)

from app import models
Base.metadata.create_all(bind=engine)


app = FastAPI()

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(auth_routes.router)
app.include_router(dashboard_routes.router)
app.include_router(patient_routes.router)
app.include_router(sales_routes.router)
app.include_router(purchase_routes.router)
app.include_router(reports_routes.router)