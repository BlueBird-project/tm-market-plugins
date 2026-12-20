from typing import List

from tm_capacity_pl.notification.modules.ke_interaction.interactions.capacity_market_model import KECapacityNotification


async def message_handler(email: str):
    """
    on email
    :param email:
    :return:
    """
    # todo: test sample email notification
    from tm_capacity_pl.notification.modules.ke_interaction.interactions.capacity_market_interactions import \
        post_notification
    from tm_capacity_pl.notification.modules.ke_interaction.service.capacity_market_service import \
        append_notifications
    from tm_capacity_pl.notification.modules.ke_interaction.service.capacity_market_service import init_notifications
    from tm_capacity_pl.notification.core.db.postgresql import dao_manager
    current_notification, current_day_notifications = append_notifications(email)
    ke_notifications: List[KECapacityNotification] = \
        await init_notifications(notification=current_notification, day_notifications=current_day_notifications,
                                 store=True)

    # for ke_notification in ke_notifications:
    #     notification = ke_notification.parse_rdf(asset_manager_id=ke_notification.asset_manager)
    #     dao_manager.notification_api.add_ke_notification(notification=ke_notification)
    post_notification(notifications=ke_notifications)
    return ke_notifications
