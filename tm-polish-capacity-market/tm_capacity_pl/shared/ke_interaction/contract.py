from typing import Optional

from ke_client import ki_object, BindingsBase, SplitURIBase, ki_split_uri
from ke_client.utils import time_utils
from rdflib import URIRef, Literal
from rdflib.plugins.sparql.sparql import Bindings
from rdflib.util import from_n3

from tm_capacity_pl.models.contract import FlexContractACK, FlexRequest
from tm_capacity_pl.shared import POLAND_TZ


@ki_object("contract", allow_partial=True)
class KEFlexContractQuery(BindingsBase):
    flex_request: Optional[URIRef]
    asset_manager: Optional[URIRef]


@ki_object("contract-ack")
class KEFlexContractACK(BindingsBase):
    ack_execution: URIRef
    asset_manager: URIRef
    flex_request: URIRef
    contract: URIRef
    evt: URIRef
    flex_result: URIRef
    accepted_flex: Literal
    price_result: URIRef
    accepted_price: Literal
    ack_time: Literal

    @property
    def ack_time_ms(self) -> int:
        return time_utils.xsd_to_ts(self.ack_time)

    def rdf_parse(self, kb_id: str) -> FlexContractACK:
        return FlexContractACK(
            contract_uri=self.contract.n3(), flex_request_uri=self.flex_request.n3(),
            asset_manager_id=ACKContractUri.parse(self.contract, prefix=kb_id).asset_manager_id,
            flex_value=self.convert_value(self.accepted_flex, float),
            price_value=self.convert_value(self.accepted_price, float),
            ack_ts=time_utils.xsd_to_ts(self.ack_time), )


@ki_split_uri(uri_template="contract_ack/${ack_time}")
class ACKExecutionUri(SplitURIBase):
    ack_time: int


@ki_split_uri(uri_template="contract/${asset_manager_id}/${ack_time}")
class ACKContractUri(SplitURIBase):
    asset_manager_id: int
    ack_time: int


@ki_object("flex-request")
class KEFlexRequest(BindingsBase):
    market: URIRef
    flex_request: URIRef
    offer_period: URIRef
    # s4ener:hasCreationTime
    ts: Literal
    ts_date_from: Literal
    ts_date_to: Literal

    @property
    def from_ts(self) -> int:
        return time_utils.xsd_to_ts(self.ts_baseline_from)

    @property
    def create_ts(self) -> int:
        return time_utils.xsd_to_ts(self.ts)

    @property
    def to_ts(self) -> int:
        return time_utils.xsd_to_ts(self.ts_baseline_to)

    @staticmethod
    def init(market_uri: URIRef, request: FlexRequest) -> 'KEFlexRequest':
        return KEFlexRequest(market_uri=market_uri, flex_request=from_n3(request.flex_request_uri),
                             offer_period=from_n3(request.offer_period_uri),
                             ts=Literal(time_utils.xsd_from_ts(request.create_ts, tz=POLAND_TZ)),
                             ts_date_from=Literal(time_utils.xsd_from_ts(request.ts_from, tz=POLAND_TZ)),
                             ts_date_to=Literal(time_utils.xsd_from_ts(request.ts_to, tz=POLAND_TZ)))

    def parse_rdf(self) -> FlexRequest:
        return FlexRequest(flex_request_uri=self.flex_request.n3(),
                           offer_period_uri=self.offer_period.n3(),
                           create_ts=time_utils.xsd_to_ts(self.ts),
                           ts_from=time_utils.xsd_to_ts(self.ts_date_from),
                           ts_to=time_utils.xsd_to_ts(self.ts_date_to))
