"""Lab-only wrapper: loads the real ReliantOps app unchanged and adds
fault-injection routes. Used only by lab/alert-experiments; never shipped."""
import asyncio

from fastapi.responses import JSONResponse

from reliantops.main import app


@app.get("/lab/5xx")
def lab_5xx():
    return JSONResponse(status_code=503, content={"lab": "forced 503"})


@app.get("/lab/slow")
async def lab_slow(seconds: float = 1.5):
    await asyncio.sleep(min(max(seconds, 0), 5))
    return {"lab": "slow", "seconds": seconds}
