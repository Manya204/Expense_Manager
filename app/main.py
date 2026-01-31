from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.controllers import user_controller, group_controller, expense_controller, balance_controller, settlement_controller

app = FastAPI(title="Smart Expense Manager")

app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.get("/")
def root():
    return FileResponse("frontend/login.html")


@app.get("/dashboard")
def dashboard():
    return FileResponse("frontend/dashboard.html")


@app.get("/group_details")
def group_details():
    return FileResponse("frontend/group_details.html")


@app.get("/expenses")
def manage_expenses():
    return FileResponse("frontend/expenses.html")


@app.get("/settlement")
def settlement():
    return FileResponse("frontend/settlement.html")

app.include_router(user_controller.router, prefix="/users", tags=["Users"])
app.include_router(group_controller.router, prefix="/groups", tags=["Groups"])
app.include_router(expense_controller.router, prefix="/expenses", tags=["Expenses"])
app.include_router(balance_controller.router, prefix="/balances", tags=["Balances"])
app.include_router(settlement_controller.router, prefix="/settlements", tags=["Settlements"])

