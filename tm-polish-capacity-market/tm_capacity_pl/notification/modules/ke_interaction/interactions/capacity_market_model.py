from typing import Optional

from ke_client import BindingsBase, ki_object, ki_split_uri, SplitURIBase
from ke_client.utils import time_utils
from rdflib import URIRef, Literal
from rdflib.util import from_n3

from tm_capacity_pl.models.contract import FlexContract
from tm_capacity_pl.models.demand import CapacityNotification
from tm_capacity_pl.shared import POLAND_TZ


@ki_object("contract")
class KEFlexContract(BindingsBase):
    flex_request: URIRef
    contract: URIRef
    market: URIRef
    asset_manager: URIRef

    flex_dp: URIRef
    price_dp: URIRef
    flex_dpr: URIRef
    price_dpr: URIRef
    flex_value: Literal
    price_value: Literal

    period_uri: URIRef
    ts_date_from: Literal
    ts_date_to: Literal

    @property
    def ts_ms(self) -> int:
        return time_utils.xsd_to_ts(self.ts)

    @property
    def ts_date_from_ms(self) -> int:
        return time_utils.xsd_to_ts(self.ts_date_from)

    @property
    def ts_date_to_ms(self) -> int:
        return time_utils.xsd_to_ts(self.ts_date_to)

    def get_price_value(self) -> Optional[float]:
        return self.convert_value(self.price_value, float)

    def get_flex_value(self) -> Optional[float]:
        return self.convert_value(self.flex_value, float)

    def rdf_parse(self, asset_manager_id: int) -> FlexContract:
        return FlexContract(
            contract_uri=self.contract.n3(), flex_request_uri=self.flex_request.n3(),
            asset_manager_id=asset_manager_id,
            flex_value=self.convert_value(self.flex_value, float),
            price_value=self.convert_value(self.price_value, float),
            ts_date_from=time_utils.xsd_to_ts(self.ts_date_from),
            ts_date_to=time_utils.xsd_to_ts(self.ts_date_to),
        )


# @ki_object("contract")
# class FlexContract(FlexContractRequest):
#     flex_request: URIRef
#     # contract: URIRef
#     asset_manager: URIRef
#
#     flex_dp: URIRef
#     cost_dp: URIRef
#     flex_dpr: URIRef
#     cost_dpr: URIRef
#     flex_value: Literal
#     cost_value: Literal
#
#     period_uri: URIRef
#     ts_date_from: Literal
#     ts_date_to: Literal
#
#     @property
#     def ts_ms(self) -> int:
#         return time_utils.xsd_to_ts(self.ts)
#
#     @property
#     def ts_date_from_ms(self) -> int:
#         return time_utils.xsd_to_ts(self.ts_date_from)
#
#     @property
#     def ts_date_to_ms(self) -> int:
#         return time_utils.xsd_to_ts(self.ts_date_to)
#
#     def get_cost_value(self) -> Optional[float]:
#         return self.convert_value(self.cost_value, float)
#
#     def get_flex_value(self) -> Optional[float]:
#         return self.convert_value(self.flex_value, float)


@ki_object("flex-demand")
class KECapacityNotification(BindingsBase):
    asset_manager: URIRef
    flex_instruction: URIRef
    flex_request: URIRef
    flex_profile: URIRef
    power_limit: URIRef
    ts: Literal
    max_consumption: URIRef
    max_consumption_value: Literal

    @staticmethod
    def init(asset_manager: URIRef, notification: CapacityNotification) -> 'KECapacityNotification':
        return KECapacityNotification(asset_manager=asset_manager,
                                      flex_request=from_n3(notification.flex_request_uri),
                                      flex_instruction=from_n3(notification.flex_instruction_uri),
                                      flex_profile=from_n3(notification.flex_profile_uri),
                                      ts=Literal(time_utils.xsd_from_ts(notification.ts, tz=POLAND_TZ)),
                                      power_limit=from_n3(notification.power_limit_uri),
                                      max_consumption=from_n3(notification.max_consumption_uri),
                                      max_consumption_value=Literal(notification.max_consumption_value))

    def parse_rdf(self, asset_manager_id) -> CapacityNotification:
        return CapacityNotification(asset_manager_id,
                                    flex_instruction_uri=self.flex_instruction.n3(),
                                    flex_request_uri=self.flex_request.n3(),
                                    flex_profile_uri=self.flex_profile.n3(),
                                    power_limit_uri=self.power_limit.n3(),
                                    max_consumption_uri=self.max_consumption.n3(),
                                    ts=time_utils.xsd_to_ts(self.ts),
                                    max_consumption_value=self.convert_value(self.max_consumption_value, float)
                                    )


@ki_object("flex-demand", allow_partial=True)
class KECapacityNotificationQuery(BindingsBase):
    flex_instruction: Optional[URIRef] = None


@ki_split_uri(uri_template="/demand/${ts}/${asset_manager_id}")
class FlexInstructionUri(SplitURIBase):
    asset_manager_id: int
    ts: int

    def power_limit_uri(self):
        return URIRef(self.append("powerlimit"))

    def profile_uri(self):
        return URIRef(self.append("profile"))

    def power_limit_max_uri(self):
        return URIRef(self.append("powerlimit/max"))
