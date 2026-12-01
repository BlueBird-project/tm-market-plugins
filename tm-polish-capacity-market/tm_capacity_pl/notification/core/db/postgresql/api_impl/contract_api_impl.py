from typing import List, Optional

from effi_onto_tools.db.postgresql.connection_wrapper import ConnectionWrapper

from tm_capacity_pl.core.db.postgresql.api_impl import QueryObject
from tm_capacity_pl.models.contract import FlexContract, FlexRequest
from tm_capacity_pl.models.demand import AssetManager
from tm_capacity_pl.notification.core.db.api.contract_api import ContractAPI


class AssetManagerQueries(QueryObject):
    __TABLE_NAME__ = "asset_manager"
    __PROJECTION__ = """ ${table_alias}."asset_manager_id",${table_alias}."asset_manager_uri"   """
    LIST = """SELECT ${projection} FROM "${table_prefix}${table_name}" as ${table_alias}      """
    GET_URI = """SELECT ${projection} FROM "${table_prefix}${table_name}" as ${table_alias} WHERE
        asset_manager_uri = :asset_manager_uri"""
    GET_ID = """SELECT ${projection} FROM "${table_prefix}${table_name}" as ${table_alias} WHERE
        asset_manager_id = :asset_manager_id"""

    INSERT = """INSERT INTO "${table_prefix}${table_name}" 
    ( "asset_manager_uri" )  VALUES (  :asset_manager_uri) 
    """


class FlexRequestQueries(QueryObject):
    __TABLE_NAME__ = "flex_request"

    __PROJECTION__ = """ ${table_alias}."flex_request_uri", ${table_alias}."offer_period_uri",
     ${table_alias}."create_ts",    ${table_alias}."create_ts", ${table_alias}."ts_from",${table_alias}."ts_to"  """
    LIST_REQUEST = """SELECT ${projection} FROM "${table_prefix}${table_name}" as ${table_alias} WHERE 
    (coalesce(:ts_from<=${table_alias}."create_time",TRUE) and  coalesce(:ts_to>=${table_alias}."create_time",TRUE))"""

    CURRENT_REQUEST = """SELECT ${projection} FROM "${table_prefix}${table_name}" as ${table_alias} WHERE 
      ${table_alias}."create_ts" = (SELECT MAX( ${table_alias}."create_ts") as max_create_ts 
      FROM "${table_prefix}${table_name}" as ${table_alias}  ) 
    """
    GET_REQUEST = """SELECT ${projection} FROM "${table_prefix}${table_name}" as ${table_alias} WHERE 
      ${table_alias}."flex_request_uri" = :flex_request_uri ) 
    """
    INSERT_REQUEST = """
    INSERT INTO "${table_prefix}${table_name}" (flex_request_uri, offer_period_uri, create_ts, ts_from, ts_to)
     VALUES (:flex_request_uri, :offer_period_uri, :create_ts, :ts_from, :ts_to)  
       ON CONFLICT  ("flex_request_uri"  ) DO UPDATE SET offer_period_uri=EXCLUDED.offer_period_uri ,  
        ts_from=EXCLUDED.ts_from ,  ts_to=EXCLUDED.ts_to     """


class FlexContractQueries(QueryObject):
    __TABLE_NAME__ = "flex_contract"
    # __PROJECTION__ = """ ${table_alias}."asset_manager_id",  ${table_alias}."flex_request_uri",
    #  ${table_alias}."contract_uri",  ${table_alias}."market_uri",  ${table_alias}."flex_dp_uri",
    #  ${table_alias}."cost_dp_uri",  ${table_alias}."flex_dpr_uri",  ${table_alias}."cost_dpr_uri",
    #  ${table_alias}."flex_value",  ${table_alias}."price_value",  ${table_alias}."period_uri_uri",
    #   ${table_alias}."ts_date_from",  ${table_alias}."ts_date_to",  ${table_alias}."ts",  ${table_alias}."ack",
    #     ${table_alias}."ack_ts",  ${table_alias}."update_ts"  """
    __PROJECTION__ = """ ${table_alias}."asset_manager_id",  ${table_alias}."flex_request_uri",
     ${table_alias}."contract_uri",    ${table_alias}."flex_value",  ${table_alias}."price_value",  
   ${table_alias}."ts_date_from",  ${table_alias}."ts_date_to",${table_alias}."update_ts"  """

    LIST_CONTRACTS = """SELECT ${projection} FROM "${table_prefix}${table_name}" as ${table_alias}     
        JOIN "${table_prefix}""" + FlexRequestQueries.__TABLE_NAME__ + """" as _fr 
        ON ${table_alias}.flex_request_uri= _fr.flex_request_uri
        WHERE COALESCE (   _fr.ts_from > :ts_from, TRUE ) AND 
         COALESCE (   _fr.ts_to < :ts_to, TRUE )
         AND COALESCE (${table_alias}."flex_request_uri"=:flex_request_uri, TRUE) 
           AND COALESCE ( ${table_alias}."asset_manager_id" =:asset_manager_id,TRUE)   """
    GET_CONTRACT = """SELECT ${projection} FROM "${table_prefix}${table_name}" as ${table_alias}     
        WHERE  "contract_uri" =:contract_uri  """

    GET_MAX_TS = """SELECT max(ts) FROM "${table_prefix}${table_name}" as ${table_alias} WHERE
        COALESCE(ack = :ack,TRUE) """
    # GET_CURRENT = """SELECT ${projection} FROM "${table_prefix}${table_name}" as ${table_alias}
    #   JOIN  ""${table_prefix}""" + AssetManagerQueries.__TABLE_NAME__ + """" as _asset_manager
    # on _asset_manager.asset_manager_id = ${table_alias}."asset_manager_id"
    # JOIN (
    # SELECT max(ts) as max_ts , ${table_alias}."asset_manager_id" FROM "${table_prefix}${table_name}" as ${table_alias}
    #   JOIN  ""${table_prefix}""" + AssetManagerQueries.__TABLE_NAME__ + """" as _asset_manager
    # on _asset_manager.asset_manager_id = ${table_alias}."asset_manager_id" WHERE
    #  COALESCE ( ${table_alias}."ack" =:ack,TRUE)
    #  AND COALESCE ( ${table_alias}."asset_manager_id" =:asset_manager_id,TRUE)
    #  GROUP BY  ${table_alias}."asset_manager_id"
    # ) _t1   on  ${table_alias}.ts = _t1=max_ts and _t1.asset_manager_id = ${table_alias}."asset_manager_id" """
    # GET = """SELECT ${projection} FROM "${table_prefix}${table_name}" as ${table_alias}
    #     WHERE contract_uri = :contract_uri """
    # GET_ID = """SELECT ${projection} FROM "${table_prefix}${table_name}" as ${table_alias} WHERE
    #     asset_manager_id = :asset_manager_id"""

    INSERT = """INSERT INTO "${table_prefix}${table_name}"  
    ( "asset_manager_id", "flex_request_uri", "contract_uri",  "flex_value", "price_value",
    "ts_date_from", "ts_date_to",   "update_ts" ) 
    VALUES 
    ( :asset_manager_id, :flex_request_uri, :contract_uri,  :flex_value, :price_value,  
    :ts_date_from, :ts_date_to,    EXTRACT(epoch FROM current_timestamp) *1000  ) 
   """

    UPDATE = """UPDATE "${table_prefix}${table_name}" SET  "ack" = :ack,
    "ack_ts" =  EXTRACT(epoch FROM current_timestamp) *1000  WHERE "contract_uri" = :contract_uri 
   """


class ContractAPIImpl(ContractAPI):
    def __init__(self, table_prefix: str):
        super(ContractAPI, self).__init__(table_prefix=table_prefix)
        self.asset_queries: AssetManagerQueries = AssetManagerQueries.build(table_prefix=table_prefix)
        self.contract_queries: FlexContractQueries = FlexContractQueries.build(table_prefix=table_prefix)
        self.flex_request_query: FlexRequestQueries = FlexRequestQueries.build(table_prefix=table_prefix)

    def current_request(self, ) -> Optional[FlexRequest]:
        with ConnectionWrapper() as conn:
            q = self.flex_request_query.CURRENT_REQUEST
            return conn.get(q=q, args={}, obj_type=FlexRequest)

    def add_request(self, request: FlexRequest) -> FlexRequest:
        with ConnectionWrapper() as conn:
            q = self.flex_request_query.INSERT_REQUEST
            create_ts = conn.insert(q=q, args=vars(request), return_id_col="create_ts")
            assert create_ts == request.create_ts
            return conn.get(q=self.flex_request_query.GET_REQUEST, args={"flex_request_uri": request.flex_request_uri},
                            obj_type=FlexRequest)

    def get_request(self, flex_request_uri: str) -> Optional[FlexRequest]:
        with ConnectionWrapper() as conn:
            return conn.get(q=self.flex_request_query.GET_REQUEST, args={"flex_request_uri": flex_request_uri},
                            obj_type=FlexRequest)

    def list_contracts(self, flex_request_uri: Optional[str] = None, asset_manager_id: Optional[int] = None) \
            -> List[FlexContract]:
        with ConnectionWrapper() as conn:
            contracts = conn.select(q=self.contract_queries.LIST_CONTRACTS,
                                    args={"ts_to": None, "ts_from": None,
                                          "flex_request_uri": flex_request_uri, "asset_manager_id": None},
                                    obj_type=FlexContract)
            return contracts

    def find_contracts(self, ts_to: int, ts_from: int) -> List[FlexContract]:
        with ConnectionWrapper() as conn:
            contracts = conn.select(q=self.contract_queries.LIST_CONTRACTS,
                                    args={"ts_to": ts_to, "ts_from": ts_from,
                                          "flex_request_uri": None, "asset_manager_id": None},
                                    obj_type=FlexContract)
            return contracts

    def get_contract(self, flex_request_uri: str, asset_manager_id: int) -> Optional[FlexContract]:
        with ConnectionWrapper() as conn:
            contract = conn.get(q=self.contract_queries.LIST_CONTRACTS,
                                args={"ts_date_to": None, "ts_date_from": None, "flex_request_uri": flex_request_uri,
                                      "asset_manager_id": None},
                                obj_type=FlexContract)
            return contract

    def get_contract_by_uri(self, contract_uri: str) -> Optional[FlexContract]:
        with ConnectionWrapper() as conn:
            contract = conn.get(q=self.contract_queries.LIST_CONTRACTS,
                                args={"contract_uri": contract_uri},
                                obj_type=FlexContract)
            return contract

    # def get_current(self, contract_ack: bool) -> List[FlexContract]:
    #     with ConnectionWrapper() as conn:
    #         # max_ts = conn.get(q=self.contract_queries.GET_MAX_TS,
    #         #                   args={"ack": contract_ack},
    #         #                   obj_type=FlexContract)
    #         contracts = conn.select(q=self.contract_queries.GET_CURRENT,
    #                                 args={"contract_ack": contract_ack, "asset_manager_id": None},
    #                                 obj_type=FlexContract)
    #         return contracts

    def add_contract(self, contract: FlexContract) -> FlexContract:
        with ConnectionWrapper() as conn:
            update_ts = conn.insert(q=self.contract_queries.INSERT, args=vars(contract),
                                    return_id_col=["update_ts"])
            contract.update_ts = update_ts
            return contract

    def list_asset_managers(self, ) -> List[AssetManager]:
        with ConnectionWrapper() as conn:
            baselines = conn.select(q=self.asset_queries.LIST, args={}, obj_type=AssetManager)
            return baselines

    def get_asset_manager(self, asset_manager_uri: str, ) -> Optional[AssetManager]:
        with ConnectionWrapper() as conn:
            return conn.get(q=self.asset_queries.GET_URI, args={"asset_manager_uri": asset_manager_uri},
                            obj_type=AssetManager)

    def get_asset_manager_id(self, asset_manager_id: int, ) -> Optional[AssetManager]:
        with ConnectionWrapper() as conn:
            return conn.get(q=self.asset_queries.GET_URI, args={"asset_manager_id": asset_manager_id},
                            obj_type=AssetManager)

    def add_asset_manager(self, asset_manager: AssetManager) -> AssetManager:
        with ConnectionWrapper() as conn:
            asset_manager_id = conn.insert(q=self.asset_queries.INSERT, args=vars(asset_manager),
                                           return_id_col=["asset_manager_id"])
            asset_manager.asset_manager_id = asset_manager_id
            return asset_manager

    # def ack_contract(self, contract_uri: str) -> FlexContract:
    #     with ConnectionWrapper() as conn:
    #         conn.update(q=self.contract_queries.UPDATE,
    #                     args={"contract_uri": contract_uri, "ack": True})
    #         contract = conn.get(q=self.contract_queries.GET, args={"contract_uri": contract_uri, },
    #                             obj_type=FlexContract)
    #
    #         return contract

    # def get_contract(self, contract_uri: str) -> Optional[FlexContract]:
    #     with ConnectionWrapper() as conn:
    #         contract = conn.get(q=self.contract_queries.GET, args={"contract_uri": contract_uri, },
    #                             obj_type=FlexContract)
    #         return contract
