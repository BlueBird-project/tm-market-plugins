from abc import abstractmethod
from typing import List, Optional

from effi_onto_tools.db.dao import DAO

from tm_capacity_pl.models.contract import FlexContract, FlexRequest
from tm_capacity_pl.models.demand import AssetManager


class ContractAPI(DAO):
    def __init__(self, table_prefix: str):
        super(ContractAPI, self).__init__(table_prefix=table_prefix)

    @abstractmethod
    def current_request(self, ) -> Optional[FlexRequest]:
        pass

    @abstractmethod
    def add_request(self, request: FlexRequest) -> FlexRequest:
        pass

    @abstractmethod
    def get_request(self, flex_request_uri: str) -> Optional[FlexRequest]:
        pass

    @abstractmethod
    def list_contracts(self, flex_request_uri: Optional[str] = None, asset_manager_id: Optional[int] = None) \
            -> List[FlexContract]:
        pass

    @abstractmethod
    def find_contracts(self, ts_to: int, ts_from: int) -> List[FlexContract]:
        pass

    @abstractmethod
    def get_contract(self, flex_request_uri: str, asset_manager_id: int) -> Optional[FlexContract]:
        pass

    def get_contract_by_uri(self, contract_uri: str) -> Optional[FlexContract]:
        pass

    @abstractmethod
    def add_contract(self, contract: FlexContract) -> FlexContract:
        pass

    @abstractmethod
    def list_asset_managers(self, ) -> List[AssetManager]:
        pass

    @abstractmethod
    def get_asset_manager(self, asset_manager_uri: str, ) -> Optional[AssetManager]:
        pass

    @abstractmethod
    def get_asset_manager_id(self, asset_manager_id: int, ) -> Optional[AssetManager]:
        pass

    @abstractmethod
    def add_asset_manager(self, asset_manager: AssetManager) -> AssetManager:
        pass
