from fastapi import FastAPI

app = FastAPI(title='Agri360 Africa')

@app.get('/api/health')
def health():
    return {'status': 'ok'}

import os
if os.environ.get("AGRI_ENABLE_CONNECTED_API") == "1":
    from app.connected_api import router
    app.include_router(router)

    from app.harvest_api import router as harvest_router
    app.include_router(harvest_router)

    from app.plot_api import router as plot_router
    app.include_router(plot_router)

    from app.cooperative_api import router as cooperative_router
    app.include_router(cooperative_router)
    from app.market_api import router as market_router
    app.include_router(market_router)

    from app.offline_api import router as offline_router
    app.include_router(offline_router)

    from app.trace_api import router as trace_router
    app.include_router(trace_router)

    from app.indicator_api import router as indicator_router
    app.include_router(indicator_router)

    from app.weather_api import router as weather_router
    app.include_router(weather_router)

    from app.readiness import router as readiness_router
    app.include_router(readiness_router)

    from app.crop_analytics import router as crop_router
    app.include_router(crop_router)
