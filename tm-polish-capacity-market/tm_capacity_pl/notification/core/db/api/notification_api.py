from abc import abstractmethod
from typing import List, Optional

from effi_onto_tools.db import TimeSpan
from effi_onto_tools.db.dao import DAO

from tm_capacity_pl.models.demand import MarketNotificationEntity, CapacityNotification


class NotificationAPI(DAO):
    def __init__(self, table_prefix: str):
        super(NotificationAPI, self).__init__(table_prefix=table_prefix)

    @abstractmethod
    def list(self, ts: Optional[TimeSpan] = None) -> List[MarketNotificationEntity]:
        pass

    @abstractmethod
    def find_by_date(self, date: str) -> List[MarketNotificationEntity]:
        pass

    @abstractmethod
    def get_by_date(self, date: str, isp: int) -> Optional[MarketNotificationEntity]:
        pass

    @abstractmethod
    def get_current(self, ) -> List[MarketNotificationEntity]:
        pass

    @abstractmethod
    def add(self, notification: MarketNotificationEntity) -> MarketNotificationEntity:
        pass

    @abstractmethod
    def get_ke_notification(self, notification: CapacityNotification) -> Optional[CapacityNotification]:
        pass

    @abstractmethod
    def add_ke_notification(self, notification: CapacityNotification) -> CapacityNotification:
        pass

    @abstractmethod
    def list_ke_notification(self, ts: Optional[TimeSpan] = None) -> List[CapacityNotification]:
        pass

    @abstractmethod
    def find_ke_notification(self, flex_instruction_uri:str) -> List[CapacityNotification]:
        pass
