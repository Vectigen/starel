"""Forward-model interfaces and backend adapters."""

from starel.forward.backend_contract import (
    BackendContract,
    BackendSourceKind,
    backend_contract_for_petitradtrans,
    backend_contract_for_tierra,
)
from starel.forward.base import ForwardModel
from starel.forward.prt_wrapper import PetitRadTransForwardModel
from starel.forward.tierra_wrapper import TierraForwardModel

__all__ = [
    "BackendContract",
    "BackendSourceKind",
    "ForwardModel",
    "PetitRadTransForwardModel",
    "TierraForwardModel",
    "backend_contract_for_petitradtrans",
    "backend_contract_for_tierra",
]
