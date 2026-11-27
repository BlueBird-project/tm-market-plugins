from typing import List

from ke_client.utils import time_utils
from rdflib import Literal, URIRef
from rdflib.util import from_n3

from tm_capacity_pl.models.contract import FlexPriceOffer, FlexContractACK, FlexAssetContract, FlexOffer
from tm_capacity_pl.shared import POLAND_TZ
from tm_capacity_pl.shared.ke_interaction.contract import KEFlexContractACK, ACKExecutionUri, ACKContractUri


def current_flex_offer() -> List[FlexOffer]:
    from tm_capacity_pl.contract.core.db.postgresql import dao_manager
    current_request = dao_manager.contract_api.current_request()
    return dao_manager.contract_api.list_flex_offer(current_request.flex_request_uri)


def current_offer() -> List[FlexPriceOffer]:
    from tm_capacity_pl.contract.core.db.postgresql import dao_manager
    current_request = dao_manager.contract_api.current_request()
    return dao_manager.contract_api.list_price_offer(current_request.flex_request_uri)


def current_contract() -> List[FlexAssetContract]:
    from tm_capacity_pl.contract.core.db.postgresql import dao_manager
    return dao_manager.contract_api.get_current_contracts()


def confirm_current_offer(flex_ratio: float = 1.0, accepted_price: float = 0) -> List[FlexContractACK]:
    from tm_capacity_pl.contract.core.db.postgresql import dao_manager
    from tm_capacity_pl.contract.modules.ke_interaction.interactions.capacity_market_interactions import \
        post_contract
    from tm_capacity_pl.core import smart_client
    kb_id = smart_client.kb_id
    ts = time_utils.current_timestamp()
    ack_uri = ACKExecutionUri(ack_time=ts, prefix=kb_id)

    contract_ack: List[KEFlexContractACK] = []
    offers = current_offer()
    for o in offers:
        o.flex_value *= flex_ratio
        asset_manager = dao_manager.asset_api.get_asset_manager(asset_manager_uri=o.asset_manager_uri)
        asset_manager_id = asset_manager.asset_manager_id
        contract_uri = ACKContractUri(ack_time=ts, asset_manager_id=asset_manager_id, prefix=kb_id)
        contract = KEFlexContractACK(ack_execution=ack_uri.uri_ref, asset_manager=from_n3(o.asset_manager_uri),
                                     flex_request=from_n3(o.flex_request_uri), contract=contract_uri.uri_ref,
                                     evt=ack_uri.append_ref("evt"),
                                     flex_result=ack_uri.append_ref("flex_result"),
                                     accepted_flex=Literal(o.flex_value * flex_ratio),
                                     price_result=ack_uri.append_ref("price_result"),
                                     accepted_price=Literal(o.price_value * (1 + flex_ratio)),
                                     ack_time=Literal(time_utils.xsd_from_ts(ts=ts, tz=POLAND_TZ))
                                     )
        if dao_manager.contract_api.find_contract(asset_manager_id=asset_manager_id,
                                                  flex_request_uri=from_n3(o.flex_request_uri).n3()) is None:
            dao_manager.contract_api.add_contract(contract.rdf_parse(kb_id=kb_id))
        contract_ack.append(contract)
    post_contract(contract_ack=contract_ack)
    return [contract.rdf_parse(kb_id=kb_id) for contract in contract_ack]
