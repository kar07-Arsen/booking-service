import logging

from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="send_booking_notification")
def send_booking_notification(booking_id: int, user_email: str, room_name: str) -> str:
    msg = f"[NOTIFY] Booking #{booking_id} for {user_email} in room '{room_name}' created"
    logger.info(msg)
    print(msg, flush=True)
    return msg