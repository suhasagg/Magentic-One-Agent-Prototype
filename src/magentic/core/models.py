from __future__ import annotations
from typing import Any,Literal,TypedDict
from pydantic import BaseModel,Field
from uuid import uuid4
class Step(BaseModel):
 id:str=Field(default_factory=lambda:str(uuid4()));objective:str
 agent:Literal["web","file","coder","terminal"];depends_on:list[str]=Field(default_factory=list)
 status:Literal["pending","running","done","failed","blocked"]="pending";attempts:int=0
 evidence:list[str]=Field(default_factory=list);result:str|None=None
class TaskLedger(BaseModel):
 goal:str;constraints:list[str]=Field(default_factory=list);steps:list[Step]=Field(default_factory=list)
 revision:int=0
class ProgressLedger(BaseModel):
 completed:list[str]=Field(default_factory=list);failed:list[str]=Field(default_factory=list)
 facts:list[str]=Field(default_factory=list);stall_count:int=0;last_agent:str|None=None
class State(TypedDict,total=False):
 request_id:str;thread_id:str;tenant_id:str;user_id:str;goal:str
 task_ledger:dict;progress_ledger:dict;next_agent:str;active_step:dict
 messages:list[dict];artifacts:list[dict];evidence:list[dict];pending_action:dict
 approved:bool;final_answer:str;iteration:int;max_iterations:int;error:str
