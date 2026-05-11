import time
import logging

from celery import shared_task

from .models import Order


logger = logging.getLogger(__name__)


@shared_task
def process_order(order_id):

    try:

        order = Order.objects.get(id=order_id)

        # simulate processing delay
        time.sleep(5)

        order.status = "preparing"
        order.save()

        logger.info(
            f"Order {order_id} moved to preparing"
        )

    except Order.DoesNotExist:

        logger.error(
            f"Order with id {order_id} does not exist"
        )