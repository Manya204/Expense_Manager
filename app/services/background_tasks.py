import asyncio
import logging
from app.db.session import SessionLocal
from app.repositories import group_repo
from app.services.balance_service import calculate_group_balances

logger = logging.getLogger(__name__)


async def recompute_group_balances(group_id: int):
    """
    Recompute balances for a single group.
    """
    db = SessionLocal()
    try:
        balances = calculate_group_balances(db, group_id)
        logger.info(
            f"[BackgroundTask] Recomputed balances for group_id={group_id}, users_count={len(balances)}"
        )
        return {"group_id": group_id, "balances": balances}
    except Exception as e:
        logger.error(
            f"[BackgroundTask] Error recomputing balances for group_id={group_id}: {str(e)}"
        )
        return None
    finally:
        db.close()


async def recompute_all_group_balances():
    """
    Recompute balances for all groups concurrently using asyncio.gather.
    """
    db = SessionLocal()
    try:
        groups = db.query(group_repo.Group).all()
        logger.info(
            f"[BackgroundTask] Starting concurrent balance recomputation for {len(groups)} groups"
        )

        if not groups:
            logger.info(
                "[BackgroundTask] No groups found, skipping balance recomputation"
            )
            return

        tasks = [recompute_group_balances(group.id) for group in groups]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        successful = sum(
            1 for r in results if r is not None and not isinstance(r, Exception)
        )
        logger.info(
            f"[BackgroundTask] Completed concurrent balance recomputation: successful={successful}, total={len(groups)}"
        )

    except Exception as e:
        logger.error(
            f"[BackgroundTask] Error in recompute_all_group_balances: {str(e)}"
        )
    finally:
        db.close()


async def periodic_balance_recomputation(interval: int = 300):
    """
    Periodically recompute balances for all groups every `interval` seconds.
    Demonstrates scheduled async tasks.
    """
    logger.info(
        f"[BackgroundTask] Starting periodic balance recomputation task (interval={interval}s)"
    )

    try:
        while True:
            await asyncio.sleep(interval)
            logger.info(
                "[BackgroundTask] Periodic task triggered, recomputing balances..."
            )
            await recompute_all_group_balances()
    except asyncio.CancelledError:
        logger.info("[BackgroundTask] Periodic balance recomputation task cancelled")
    except Exception as e:
        logger.error(f"[BackgroundTask] Error in periodic task: {str(e)}")
