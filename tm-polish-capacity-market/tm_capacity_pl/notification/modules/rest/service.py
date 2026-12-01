from typing import List

from tm_capacity_pl.notification.modules.ke_interaction.interactions.capacity_market_model import KECapacityNotification
from tm_capacity_pl.shared import POLAND_TZ


async def sample_notification() -> List[KECapacityNotification]:
    from tm_capacity_pl.notification.modules.market.message_parser import process_message
    from tm_capacity_pl.notification.modules.market.message_generator import init_message
    from tm_capacity_pl.notification.modules.ke_interaction.service.capacity_market_service import init_notifications
    from tm_capacity_pl.notification.core.db.postgresql import dao_manager
    email = init_message(day=26, month=11, year=2026, time_from=17, time_to=18, ratio=0.555)
    current_notification = process_message(email=email)
    notification_entities = dao_manager.notification_api.get_by_date(date=current_notification.date)
    notifications = [ne.convert_to_notification(tz_info=POLAND_TZ) for ne in notification_entities]
    notifications.append(current_notification)
    ke_notifications: List[KECapacityNotification] = \
        await init_notifications(notification=current_notification, day_notifications=notifications)
    return ke_notifications


async def post_sample_notification():
    from tm_capacity_pl.notification.modules.ke_interaction.interactions.capacity_market_interactions import \
        post_notification
    notifications = await sample_notification()
    return post_notification(notifications=notifications)


def sample_email() -> str:
    from tm_capacity_pl.notification.modules.market.message_generator import init_message
    return init_message(day=26, month=11, year=2026, time_from=17, time_to=18, ratio=0.555)
