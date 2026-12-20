from dataclasses import dataclass
from typing import Optional
from zoneinfo import ZoneInfo

from tm_capacity_pl.notification.modules.market.message_parser import CapacityMarketNotification


@dataclass
class AssetManager:
    asset_manager_uri: str
    asset_manager_id: Optional[int] = None


@dataclass
class PowerDemandDAO:
    # date timestamp in milliseconds
    ts: int
    # start hour (0-23)
    demand_start: int
    # end hour (0-23)
    demand_end: int
    capacity_obligation_ratio: float
    contracted_capacity: float
    reference_power: float
    update_time: Optional[int] = None

    @property
    def max_power(self) -> float:
        return self.reference_power - (self.contracted_capacity * self.capacity_obligation_ratio)

    @property
    def demand_start_ts_ms(self):
        return self.ts + self.demand_start * 3600000


# @dataclass
# class BaselineCorrection:
#     demand_id: int
#     baseline_id: int
#     # max_correction:float
#     baseline_correction: float
#     baseline_final: float


@dataclass
class DeliveredCapacity:
    asset_manager_id: int
    flex_instruction: str
    flex_offer: str
    flex_profile: str
    power_limit: str
    max_consumption: str
    ts: int
    expected_capacity: float
    delivered_capacity: float
    max_consumption_value: float


@dataclass
class MarketNotificationEntity:
    email: str
    date: str
    isp: int
    ratio: float
    ts: int
    notification_id: Optional[int] = None

    def convert_to_notification(self, tz_info: ZoneInfo) -> CapacityMarketNotification:
        return CapacityMarketNotification(date=self.date, start_time=self.isp, end_time=self.isp + 1,
                                          ratio=self.ratio).set_timezone(tzinfo=tz_info)


@dataclass
class CapacityNotification:
    asset_manager_id: int
    flex_instruction_uri: str
    flex_request_uri: str
    flex_profile_uri: str
    power_limit_uri: str
    ts: int
    max_consumption_uri: str
    max_consumption_value: float
    update_ts: Optional[int] = None

    def __eq__(self, other):
        if not isinstance(other, CapacityNotification):
            return NotImplemented

        return (
                self.asset_manager_id == other.asset_manager_id
                and self.flex_instruction_uri == other.flex_instruction_uri
                and self.flex_request_uri == other.flex_request_uri
                and self.flex_profile_uri == other.flex_profile_uri
                and self.power_limit_uri == other.power_limit_uri
                and self.ts == other.ts
                and self.max_consumption_uri == other.max_consumption_uri
                and self.max_consumption_value == other.max_consumption_value
        )
