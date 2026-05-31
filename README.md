# MedBill Pro - Medical Billing System

A premium, glassmorphic medical billing and inventory management system built with Python (FastAPI), SQLAlchemy, PostgreSQL, and modern client-side dynamic interfaces.

---

## ✨ Features
*   **Analytics Dashboard**: High-level widgets summarizing gross sales revenue, total patients, low stock warnings, a dynamic Chart.js transaction history line chart, and recent invoice listings.
*   **Billing & POS Invoice Panel**: An interactive billing screen featuring autocomplete medicine searches, available stock validators, discount computation, and print routing.
*   **Print-Optimized Receipts**: Printable invoices styled with clean margins and layout structures suitable for physical printing (`window.print()`).
*   **Inventory & Stock Replenishment Ledger**: Double-tabbed dashboard to manage the medicine catalog, configure unit rates, track supplier stock additions, and view logs.
*   **Patient Directory**: Searchable patient database with integrated modals for CRUD operations.
*   **Financial & Valuation Reports**: Range query filters to audit revenue aggregates and current inventory values (`stock * rate`).
*   **Cookie Session Authentication**: Cookie checks and secure redirects mapping admin credentials.

---

## 🚀 Installation & Setup

### 1. Database Configuration
The application connects to **PostgreSQL**.
1. Verify that your PostgreSQL server is running locally on port `5432`.
2. Connect to your database server using pgAdmin, psql, or similar tools:
   * **Username**: `postgres`
   * **Password**: `12345` (If your password is different, update the `DATABASE_URL` in [database.py](file:///c:/Users/VAIBHAV/Desktop/medical_billing/app/database.py))
3. Create a database named `medical_billing`:
   ```sql
   CREATE DATABASE medical_billing;
   ```

### 2. Dependency Installation
Activate your virtual environment and install the required modules from the `requirements.txt` file:
```bash
.\venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Launching the App
Simply double-click the **`run.bat`** file in the root folder, or run the command below:
```bash
.\venv\Scripts\python -m uvicorn app.main:app --reload
```

Open your browser and navigate to:
👉 **[http://localhost:8000](http://localhost:8000)**

---

## 🔑 Default Credentials
* **Username**: `admin`
* **Password**: `admin`
