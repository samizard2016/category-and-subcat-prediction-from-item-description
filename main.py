import fastapi
import uvicorn 
from typing import Optional
from pre.api_ext import router

api = fastapi.FastAPI()

@api.get('/')
def index():
    return "Hello FastAPI"

@api.get('/api/calculate')
def calculate(x: int, y: int, z: Optional[int] = None):
    if z==0:
        _d = {'error': "z cannot be zero"}
        return fastapi.responses.JSONResponse(status_code=400,content=_d)
    result = x + y
    if z is not None:
        result /= z
    return {
        'x': x,
        'y': y,
        'z': z,
        'result': result
        }

@api.get('/api/add')
def add(x: int, y: int):
    value = x + y
    return {
        "msg":"welcome to fastAPI",
        'x':x,
        'y': y,
        'result':value}

@api.get('/api/subtract')
def subtract(x: int, y: int):
    value = x - y
    return {'result':value}
api.include_router(router)

uvicorn.run(api,port=8080,host="127.0.0.1")