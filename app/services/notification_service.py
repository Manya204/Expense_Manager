import asyncio
import logging
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.repositories import group_repo

logger = logging.getLogger(__name__)


async def notify_group_members_internal(
    group_id: int, expense_description: str, paid_by_user_id: int
):
    db = SessionLocal()
    try:
        members = group_repo.get_group_members(db, group_id)
        print(f"[DEBUG] Fetched {len(members)} members for group_id={group_id}")
        logger.info(
            f"[Notification] Starting concurrent notifications for group_id={group_id}, members_count={len(members)}"
        )

        notification_tasks = [
            simulate_send_notification(member.id, member.user_name, expense_description)
            for member in members
            if member.id != paid_by_user_id
        ]

        if notification_tasks:
            print(f"[DEBUG] Running {len(notification_tasks)} notification tasks")
            await asyncio.gather(*notification_tasks, return_exceptions=True)
        else:
            print("[DEBUG] No notification tasks to run")

        logger.info(
            f"[Notification] Completed concurrent notifications for group_id={group_id}, notified={len(notification_tasks)} members"
        )
    except Exception as e:
        print(f"[DEBUG] Error in notify_group_members_internal: {str(e)}")
        logger.error(
            f"[Notification] Error notifying group members: group_id={group_id}, error={str(e)}"
        )
    finally:
        db.close()


async def notify_group_members(
    db: Session, group_id: int, expense_description: str, paid_by_user_id: int
):
    try:
        members = group_repo.get_group_members(db, group_id)
        logger.info(
            f"[Notification] Starting concurrent notifications for group_id={group_id}, members_count={len(members)}"
        )

        notification_tasks = [
            simulate_send_notification(member.id, member.user_name, expense_description)
            for member in members
            if member.id != paid_by_user_id
        ]

        if notification_tasks:
            await asyncio.gather(*notification_tasks, return_exceptions=True)

        logger.info(
            f"[Notification] Completed concurrent notifications for group_id={group_id}, notified={len(notification_tasks)} members"
        )
    except Exception as e:
        logger.error(
            f"[Notification] Error notifying group members: group_id={group_id}, error={str(e)}"
        )


async def simulate_send_notification(
    user_id: int, user_name: str, expense_description: str
):
    try:
        await asyncio.sleep(0.1)
        print(
            f"[DEBUG] Sending notification to user_id={user_id}, user_name={user_name}"
        )
        logger.info(
            f"[Notification] Sent notification to user_id={user_id} ({user_name}): {expense_description}"
        )
    except Exception as e:
        print(f"[DEBUG] Error sending notification to user_id={user_id}: {str(e)}")
        logger.error(
            f"[Notification] Failed to send notification to user_id={user_id}: {str(e)}"
        )
