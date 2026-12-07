from fastapi import FastAPI

app = FastAPI(title='Agri360 Africa')

@app.get('/api/health')
def health():
    return {'status': 'ok'}

import os
if os.environ.get("AGRI_ENABLE_CONNECTED_API") == "1":
    from app.connected_api import router
    app.include_router(router)
