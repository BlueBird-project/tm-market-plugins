from typing import List, Any

from fastapi import APIRouter
from starlette.responses import PlainTextResponse

from tm_capacity_pl.models.contract import FlexRequest

router = APIRouter(prefix="/notification")


@router.post("/init")
@router.get("/init")  # remove GET: TODO:
async def init_sample_ke_message() -> List:
    from tm_capacity_pl.notification.modules.rest import service
    return await service.sample_notification(hour=17, ratio=0.171717)


@router.post("/sample/email", description="Initialize sample email without and processing",
             response_class=PlainTextResponse)
@router.get("/sample/email", description="Initialize sample email without and processing",
            response_class=PlainTextResponse)
async def init_sample_email() -> Any:
    from tm_capacity_pl.notification.modules.rest import service
    return service.sample_email()


@router.post("/send/{hour}/", description="Init and send")
@router.get("/send/{hour}/", description="Init and send")  # remove GET: TODO:
async def send_sample_message(hour: int, ratio: float = 0.55) -> Any:
    # TODO start contract background job
    from tm_capacity_pl.notification.modules.rest import service
    return await service.post_sample_notification(hour=hour, ratio=ratio)


@router.post("/start_sample/{hour}/", description="Initialize whole notification process - init email and store notifications")
@router.get("/start_sample/{hour}/")  # remove GET: TODO:
async def start_notification_process(hour: int, ratio: float = 0.55) -> Any:
    # TODO start contract background job
    from tm_capacity_pl.notification.modules.rest import service
    email = service.sample_email(hour=hour,ratio=ratio)
    from tm_capacity_pl.notification.modules.market.service import message_handler
    return await message_handler(email=email)


@router.get("/current_notification")
async def current_notification() -> Any:
    from tm_capacity_pl.notification.modules.rest import service
    return service.get_current_notification()


@router.get("/current_ke_notification")
async def current_notification() -> Any:
    from tm_capacity_pl.notification.modules.rest import service
    return service.get_current_ke_notification()


@router.post("/send_current_notifications")
async def send_current_notifications() -> Any:
    from tm_capacity_pl.notification.modules.rest import service
    return service.send_current_notifications()


@router.get("/current_request")
async def current_request() -> Any:
    from tm_capacity_pl.notification.modules.rest import service
    return service.current_request()


@router.get("/scan_contract")
async def scan_contract() -> Any:
    from tm_capacity_pl.notification.modules.rest import service
    return service.scan_contract()


@router.get("/list_contracts")
async def list_contracts(request_uri: str) -> Any:
    from tm_capacity_pl.notification.modules.rest import service
    return service.list_contracts(flex_request_uri=request_uri)
