from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from . import store

app = FastAPI(title='AgentTrace', description='A lightweight execution recorder for AI agent workflows.', version='0.1.0')
store.init_db()
app.mount('/static', StaticFiles(directory='agenttrace/static'), name='static')

class RunIn(BaseModel): name: str = Field(min_length=1, max_length=120)
class StepIn(BaseModel):
    name: str
    kind: str = 'tool'
    input: dict | list | str | None = None
    output: dict | list | str | None = None
    status: str = 'success'
    error: str | None = None
    duration_ms: float | None = None
class FinishIn(BaseModel): status: str = 'success'; error: str | None = None

@app.get('/')
def home(): return FileResponse('agenttrace/static/index.html')
@app.post('/api/runs', status_code=201)
def create_run(data: RunIn): return {'id': store.start_run(data.name), 'status':'running'}
@app.post('/api/runs/{run_id}/steps', status_code=201)
def create_step(run_id: int, data: StepIn):
    if not store.get_run(run_id): raise HTTPException(404,'Run not found')
    store.add_step(run_id,data.name,data.kind,data.input,data.output,data.status,data.error,data.duration_ms)
    return {'ok':True}
@app.post('/api/runs/{run_id}/finish')
def finish(run_id: int, data: FinishIn):
    if not store.get_run(run_id): raise HTTPException(404,'Run not found')
    store.finish_run(run_id,data.status,data.error); return {'ok':True}
@app.get('/api/runs')
def runs(): return store.list_runs()
@app.get('/api/runs/{run_id}')
def run_detail(run_id: int):
    data=store.get_run(run_id)
    if not data: raise HTTPException(404,'Run not found')
    return data
@app.get('/health')
def health(): return {'status':'ok'}
