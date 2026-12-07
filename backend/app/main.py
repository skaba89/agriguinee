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
