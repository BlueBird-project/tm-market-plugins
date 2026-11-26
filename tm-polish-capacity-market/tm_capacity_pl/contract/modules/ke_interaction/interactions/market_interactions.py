import logging
from typing import List

from ke_client import KIHolder, is_nil
from ke_client.ki_model import KIPostResponse

from tm_capacity_pl.contract.modules.ke_interaction.interactions.market_model import EnergyMarketBindings

ki = KIHolder()


@ki.post("market")
def _publish_market_information():
    return [EnergyMarketBindings()]


@ki.answer("market")
def market_information(ki_id, bindings):
    return [EnergyMarketBindings()]


def publish_market_information():
    try:
        resp: KIPostResponse = _publish_market_information()
    except Exception as ex:
        logging.error(f"Failed to publish market information: {ex}")
