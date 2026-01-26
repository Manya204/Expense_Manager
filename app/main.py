from fastapi import FastAPI
from app.controllers import user_controller

app = FastAPI(title="Smart Expense Manager")

app.include_router(user_controller.router, prefix="/users", tags=["Users"])

@app.get("/")
def root():
    return {"message": "Smart Expense Manager API is running!"}
