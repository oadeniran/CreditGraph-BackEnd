"""Public underwriter records for the selected chain."""

import asyncio
from fastapi import APIRouter, Depends, HTTPException

from core.contracts import agent_signers

from services import chain_reader
from api.deps import chain_param

router = APIRouter()


@router.get("/agents")
async def underwriter_agents(chain: str = Depends(chain_param)):
    """Read the configured underwriters' public onchain records."""
    records = await asyncio.gather(*(
        chain_reader.a_agent_record(chain, signer.address) for signer in agent_signers
    ))
    if records and not any(records):
        raise HTTPException(status_code=503, detail="Underwriter status is unavailable.")
    return {"chain": chain, "agents": [record for record in records if record]}
