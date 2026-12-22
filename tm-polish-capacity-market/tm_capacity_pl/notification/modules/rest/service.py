import datetime
from typing import List, Dict

from rdflib import URIRef
from rdflib.util import from_n3

from tm_capacity_pl.models.demand import CapacityNotification
from tm_capacity_pl.notification.modules.ke_interaction.interactions.capacity_market_model import \
    KECapacityNotification, KEFlexContract
from tm_capacity_pl.shared import POLAND_TZ
from tm_capacity_pl.utils import TimeSpan


async def sample_notification(hour: int, ratio=0.55,store_notification=False) -> List[KECapacityNotification]:
    from tm_capacity_pl.notification.modules.market.message_parser import process_message
    from tm_capacity_pl.notification.modules.market.message_generator import init_message
    from tm_capacity_pl.notification.modules.ke_interaction.service.capacity_market_service import init_notifications
    from tm_capacity_pl.notification.core.db.postgresql import dao_manager
    cur_dt = datetime.datetime.now(tz=POLAND_TZ) + datetime.timedelta(days=1, )
    email = init_message(day=cur_dt.day, month=cur_dt.month, year=cur_dt.year, time_from=hour, time_to=hour + 1,
                         ratio=ratio)
    current_notification = process_message(email=email)
    notification_entities = dao_manager.notification_api.find_by_date(date=current_notification.date)
    notifications = [ne.convert_to_notification(tz_info=POLAND_TZ) for ne in notification_entities]
    notifications.append(current_notification)
    ke_notifications: List[KECapacityNotification] = \
        await init_notifications(notification=current_notification, day_notifications=notifications,store=store_notification)
    return ke_notifications


async def post_sample_notification(hour: int, ratio: float = 0.55,store_notification=False):
    from tm_capacity_pl.notification.modules.ke_interaction.interactions.capacity_market_interactions import \
        post_notification
    notifications = await sample_notification(hour=hour, ratio=ratio,store_notification=store_notification)
    return post_notification(notifications=notifications)


def sample_email(hour:int=17,ratio=0.555) -> str:
    from tm_capacity_pl.notification.modules.market.message_generator import init_message
    cur_dt = datetime.datetime.now(tz=POLAND_TZ)

    return init_message(day=cur_dt.day, month=cur_dt.month, year=cur_dt.year, time_from=hour, time_to=hour+1, ratio=ratio)
    # return init_message(day=26, month=11, year=2026, time_from=17, time_to=18, ratio=0.555)


def current_request():
    from tm_capacity_pl.notification.core.db.postgresql import dao_manager
    return dao_manager.contract_api.current_request()


def list_contracts(flex_request_uri: str):
    from tm_capacity_pl.notification.core.db.postgresql import dao_manager
    return dao_manager.contract_api.list_contracts(flex_request_uri=flex_request_uri)


def scan_contract():
    from tm_capacity_pl.notification.modules.ke_interaction.interactions.capacity_market_interactions import \
        get_contract
    contracts: List[KEFlexContract] = get_contract()
    from tm_capacity_pl.notification.core.db.postgresql import dao_manager
    for c in contracts:
        db_contract = dao_manager.contract_api.get_contract_by_uri(contract_uri=c.contract.n3())
        if db_contract is None:
            from tm_capacity_pl.notification.modules.ke_interaction.service.capacity_market_service import \
                store_contract
            store_contract(contract=c)
    return contracts


def get_current_notification():
    from tm_capacity_pl.notification.core.db.postgresql import dao_manager
    return dao_manager.notification_api.get_current()


def get_current_ke_notification() -> List[CapacityNotification]:
    from tm_capacity_pl.notification.core.db.postgresql import dao_manager
    dt_from = datetime.datetime.now().replace(hour=0, minute=0, second=0, microsecond=0, tzinfo=POLAND_TZ)
    dt_to = dt_from.replace(hour=23, minute=59, second=59)
    ts = TimeSpan(ts_from=int(dt_from.timestamp() * 1000), ts_to=int(dt_to.timestamp() * 1000))
    return dao_manager.notification_api.list_ke_notification(ts=ts)


def send_current_notifications():
    from tm_capacity_pl.notification.modules.ke_interaction.interactions.capacity_market_interactions import \
        post_notification
    from tm_capacity_pl.notification.core.db.postgresql import dao_manager
    notifications = get_current_ke_notification()
    ke_notifications = []
    assets: Dict[int, URIRef] = {}
    for n in notifications:
        if n.asset_manager_id not in assets:
            uri = from_n3(dao_manager.contract_api.get_asset_manager_id(
                asset_manager_id=n.asset_manager_id).asset_manager_uri)
            assert isinstance(uri, URIRef)
            assets[n.asset_manager_id] = uri
        ke_notifications.append(
            KECapacityNotification.init(asset_manager=assets[n.asset_manager_id], notification=n))

    return post_notification(notifications=ke_notifications)
