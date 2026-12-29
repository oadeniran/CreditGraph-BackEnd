"""Market routes, chain-aware."""

import asyncio
from fastapi import APIRouter, Depends, HTTPException

from services import chain_reader
from api.deps import chain_param

router = APIRouter()


@router.get("/market/overview")
async def overview(chain: str = Depends(chain_param)):
    pool, insurance, treasury, rates, limits, grace = await asyncio.gather(
        chain_reader.a_pool_stats(chain),
        chain_reader.a_insurance_state(chain),
        chain_reader.a_treasury_state(chain),
        chain_reader.a_rate_curves(chain),
        chain_reader.a_tier_base_limits(chain),
        chain_reader.a_grace_period(chain),
    )
    if not pool and not rates.get("curves") and not insurance and not treasury:
        raise HTTPException(status_code=503, detail=f"Market data unavailable on {chain}")
    return {
        "chain": chain,
        "pool": pool,
        "insurance": insurance,
        "treasury": treasury,
        "rate_curves": rates,
        "tier_base_limits_usdc": limits,
        "grace_period_seconds": grace,
    }


@router.get("/market/insurance")
async def insurance(chain: str = Depends(chain_param)):
    s = await chain_reader.a_insurance_state(chain)
    s["chain"] = chain
    return s


@router.get("/market/treasury")
async def treasury(chain: str = Depends(chain_param)):
    s = await chain_reader.a_treasury_state(chain)
    s["chain"] = chain
    return s