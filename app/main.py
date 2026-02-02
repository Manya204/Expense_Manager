from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
import asyncio
from app.controllers import (
    user_controller,
    group_controller,
    expense_controller,
    balance_controller,
    settlement_controller,
)
from app.utils.logging_config import logger
from app.services.background_tasks import periodic_balance_recomputation

logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
logging.getLogger("sqlalchemy.pool").setLevel(logging.WARNING)

logger.info("[Startup] Smart Expense Manager starting up...")

background_tasks = []


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for FastAPI app.
    Demonstrates asyncio task management and scheduled tasks.
    """
    logger.info("[Lifespan] Application startup event triggered")

    try:
        balance_task = asyncio.create_task(periodic_balance_recomputation(interval=300))
        background_tasks.append(balance_task)
        logger.info("[Lifespan] Started periodic balance recomputation task")
    except Exception as e:
        logger.error(f"[Lifespan] Error starting background tasks: {str(e)}")

    yield

    logger.info("[Lifespan] Application shutdown event triggered")

    try:
        for task in background_tasks:
            if not task.done():
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass

        logger.info(f"[Lifespan] Cancelled {len(background_tasks)} background tasks")
    except Exception as e:
        logger.error(f"[Lifespan] Error cancelling background tasks: {str(e)}")


app = FastAPI(title="Smart Expense Manager", lifespan=lifespan)

app.add_middleware( 
    CORSMiddleware, 
    allow_origins=["*"], 
    allow_credentials=True, 
    allow_methods=["*"], 
    allow_headers=["*"], 
    )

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
app.include_router(
    settlement_controller.router, prefix="/settlements", tags=["Settlements"]
)
