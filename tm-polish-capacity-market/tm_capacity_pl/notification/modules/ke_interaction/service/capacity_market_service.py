import logging
from collections import defaultdict
from typing import List, Dict, Optional, Callable, Tuple

from ke_client.utils import time_utils
from rdflib import Literal, URIRef, Node
from rdflib.util import from_n3

from tm_capacity_pl.models.contract import FlexContract, FlexRequest
from tm_capacity_pl.models.demand import PowerDemandDAO, MarketNotificationEntity, AssetManager, CapacityNotification
from tm_capacity_pl.notification.modules.ke_interaction.interactions.capacity_market_model import \
    KEFlexContract, KECapacityNotification, KECapacityNotificationQuery
from tm_capacity_pl.notification.modules.market.message_parser import CapacityMarketNotification
from tm_capacity_pl.shared import POLAND_TZ
from tm_capacity_pl.shared.ke_interaction.contract import KEFlexRequest
from tm_capacity_pl.utils import TimeSpan, str_to_uri


def append_notifications(email: str) -> Tuple[CapacityMarketNotification, List[CapacityMarketNotification]]:
    from tm_capacity_pl.notification.modules.market.message_parser import process_message
    from tm_capacity_pl.notification.core.db.postgresql import dao_manager

    current_notification: CapacityMarketNotification = process_message(email=email, tz=POLAND_TZ)
    db_notification = dao_manager.notification_api.get_by_date(date=current_notification.date,
                                                               isp=current_notification.start_time)
    if db_notification is not None:
        # TODO: uncomment this line
        # assert db_notification.ratio==current_notification.ratio
        pass
    else:
        dao_manager.notification_api.add(
            notification=MarketNotificationEntity(email=email, date=current_notification.date,
                                                  isp=current_notification.start_time,
                                                  ratio=current_notification.ratio,
                                                  ts=current_notification.start_ts))
    notification_entities = dao_manager.notification_api.find_by_date(date=current_notification.date)
    notifications = [ne.convert_to_notification(tz_info=POLAND_TZ) for ne in notification_entities]
    return current_notification, notifications
    # return [current_notification]


def convert_demand_to_notification(contract: FlexContract, day_ts: int, demands: List[PowerDemandDAO]) -> List[
    KECapacityNotification]:
    from tm_capacity_pl.notification.modules.ke_interaction.interactions.capacity_market_model import \
        FlexInstructionUri
    logging.info("Sending KE notification ")
    ke_notifications: List[KECapacityNotification] = []
    from tm_capacity_pl.notification.core.db.postgresql import dao_manager
    request = dao_manager.contract_api.current_request()
    if request is None:
        raise Exception("There is no initialized  flex request")
    # contracts = dao_manager.contract_api.list_contracts(flex_request_uri=request.flex_request_uri)
    # for contract in contracts:
    flex_request_uri = contract.flex_request_uri
    am = dao_manager.contract_api.get_asset_manager_id(asset_manager_id=contract.asset_manager_id)

    for demand in demands:
        if demand is not None:
            fi = FlexInstructionUri(asset_manager_id=contract.asset_manager_id, ts=day_ts,
                                    prefix=str_to_uri(am.asset_manager_uri))
            n = KECapacityNotification(asset_manager=str_to_uri(am.asset_manager_uri), flex_instruction=fi.uri_ref,
                                       flex_request=flex_request_uri,
                                       flex_profile=fi.profile_uri(), power_limit=fi.power_limit_uri(),
                                       ts=Literal(
                                           time_utils.xsd_from_ts(ts=demand.demand_start_ts_ms, tz=POLAND_TZ)),
                                       max_consumption=fi.power_limit_max_uri(),
                                       max_consumption_value=Literal(demand.max_power))
            ke_notifications.append(n)
    #     TODO: check if KE server filters by bindings , e.g. we want notifications only for our asset and not for other
    return ke_notifications


async def init_ke_notifications(contract: FlexContract, current_notification: List, power_history) -> List[
    KECapacityNotification]:
    from tm_capacity_pl.notification.modules.market.power_obligation import calc_obligation
    from tm_capacity_pl.notification.core.db.postgresql import dao_manager
    result = []
    power_obligation: Dict[int, List[Optional[PowerDemandDAO]]]
    power_obligation = calc_obligation(notification=current_notification, power_history=power_history,
                                       contracted_capacity=contract.flex_value)
    for d, demands in power_obligation.items():
        ke_notifications = convert_demand_to_notification(contract=contract, day_ts=d,
                                                          demands=[dem for dem in demands if dem is not None])
        result += ke_notifications
    return result


async def init_notifications(notification: CapacityMarketNotification,
                             day_notifications: List[CapacityMarketNotification], store=False) \
        -> List[KECapacityNotification]:
    from tm_capacity_pl.notification.modules.ke_interaction.interactions.capacity_market_interactions import \
        request_consumption
    from tm_capacity_pl.notification.core.db.postgresql import dao_manager
    if len(day_notifications) == 0:
        return []
    assert day_notifications[0].date == notification.date

    sort_func: Callable[[CapacityMarketNotification], int] = lambda x: x.start_time
    day_notifications.sort(key=sort_func)
    # first notification - 10 work days before first notification
    current_notification: CapacityMarketNotification = day_notifications[0]
    contracts = dao_manager.contract_api.find_contracts(ts_from=current_notification.start_ts,
                                                        ts_to=current_notification.end_ts)
    grouped_contracts = defaultdict(list)

    for c in contracts:
        grouped_contracts[c.asset_manager_id].append(c)

    # if len(contracts) > 1:
    #     raise ValueError("Illegal amount of contracts , currently supported only one")
    result = []
    for asset_id, contracts in grouped_contracts.items():
        if len(contracts) > 1:
            logging.error(f"Illegal amount of contract (only one allowed) for asset manager: {asset_id}")
        contract = contracts[0]
        am = dao_manager.contract_api.get_asset_manager_id(asset_manager_id=contract.asset_manager_id)
        current_consumption = request_consumption(asset_uri=from_n3(am.asset_manager_uri),
                                                  ts=TimeSpan(ts_from=(current_notification.end_ts - 24 * 25 * 3600000),
                                                              ts_to=current_notification.end_ts))
        from tm_capacity_pl.models.contract import ConsumptionPower
        for asset_uri, cc in current_consumption.items():
            power_history = [ConsumptionPower(ts=c.ts_ms, granularity_ms=3600000, value=c.get_value()) for c in cc]

            result = await init_ke_notifications(contract, day_notifications, power_history)
            if store:
                for ke_notification in result:
                    notification = ke_notification.parse_rdf(asset_manager_id=contract.asset_manager_id)
                    db_notification = dao_manager.notification_api.get_ke_notification(notification=notification)
                    if db_notification is None:
                        dao_manager.notification_api.add_ke_notification(notification=notification)
                    else:
                        pass
                        if db_notification != notification:
                            logging.error(f"Ke notification has changed , using old one")
                        # todo: uncomment:
                        # assert db_notification == notification

    return result


# async def init_message(notification: CapacityMarketNotification) -> List[KECapacityNotification]:
#     power_obligation: Dict[int, List[Optional[PowerDemandDAO]]] = await init_notifications(
#         notifications=[notification])
#     for d, demands in power_obligation.items():
#         ke_notifications = convert_demand_to_notification(day_ts=d, demands=[dem for dem in demands if dem is not None])
#         return ke_notifications


def store_contract(contract: KEFlexContract):
    from tm_capacity_pl.notification.core.db.postgresql import dao_manager

    am = dao_manager.contract_api.get_asset_manager(asset_manager_uri=contract.asset_manager.n3())
    if am is None:
        am = dao_manager.contract_api.add_asset_manager(
            asset_manager=AssetManager(asset_manager_uri=contract.asset_manager.n3()))
    contract_db = dao_manager.contract_api.get_contract(flex_request_uri=contract.flex_request.n3(),
                                                        asset_manager_id=am.asset_manager_id)
    request_db = dao_manager.contract_api.get_request(flex_request_uri=contract.flex_request.n3())
    if request_db is None:
        create_ts = Literal(time_utils.xsd_from_ts(contract.ts_date_from_ms - 3600000 * 24))
        dao_manager.contract_api.add_request(
            FlexRequest(flex_request_uri=contract.flex_request.n3(), offer_period_uri=contract.period_uri.n3(),
                        create_ts=create_ts, ts_from=contract.ts_date_from_ms, ts_to=contract.ts_date_to_ms))
    if contract_db is None:
        contract_db = contract.rdf_parse(asset_manager_id=am.asset_manager_id)

        dao_manager.contract_api.add_contract(contract=contract_db)
    return contract_db


def process_flex_request(bindings: List[KEFlexRequest]):
    from tm_capacity_pl.notification.core.db.postgresql import dao_manager
    for request in bindings:
        dao_manager.contract_api.add_request(request=request.parse_rdf())


def get_current_demands(query: List[KECapacityNotificationQuery]):
    from tm_capacity_pl.notification.core.db.postgresql import dao_manager
    notifications: List[CapacityNotification] = []
    if len(query) > 0:
        for q in query:
            notifications += dao_manager.notification_api.find_ke_notification(
                flex_instruction_uri=q.flex_instruction.n3())

    else:
        ts_from = time_utils.current_timestamp() - 24 * 3600
        ts = TimeSpan(ts_from=ts_from, ts_to=ts_from + 48 * 3600)
        notifications = dao_manager.notification_api.list_ke_notification(ts=ts)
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
    return ke_notifications
