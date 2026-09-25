from uuid import uuid4
from fastapi import FastAPI
from pydantic import BaseModel
from langgraph.types import Command
from magentic.core.graph import build
app=FastAPI(title="Magentic-Inspired Production Agent");graph=build()
class Run(BaseModel):goal:str;tenant_id:str="demo";user_id:str="user";thread_id:str|None=None
@app.get("/health")
async def health():return {"ok":True}
@app.post("/v1/run")
async def run(r:Run):
 tid=r.thread_id or str(uuid4());s={"request_id":str(uuid4()),"thread_id":tid,"tenant_id":r.tenant_id,"user_id":r.user_id,
 "goal":r.goal,"messages":[],"artifacts":[],"evidence":[],"max_iterations":30}
 out=await graph.ainvoke(s,config={"configurable":{"thread_id":tid}});return {"thread_id":tid,"state":out}
@app.post("/v1/resume/{thread_id}")
async def resume(thread_id:str,approve:bool):
 return await graph.ainvoke(Command(resume={"approve":approve}),config={"configurable":{"thread_id":thread_id}})
