from fastapi import FastAPI

app = FastAPI(title='Agri360 Africa')

@app.get('/api/health')
def health():
    return {'status': 'ok'}
