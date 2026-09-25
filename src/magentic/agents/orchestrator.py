from pydantic import BaseModel
from typing import Literal
from magentic.core.models import Step,TaskLedger,ProgressLedger
class PlanOut(BaseModel):steps:list[Step]
class Orchestrator:
 def __init__(self,llm=None):self.llm=llm
 async def plan(self,state):
  if self.llm:
   prompt="""Decompose GOAL into safe executable steps assigned only to web,file,coder,terminal.
Dependencies must reference earlier step IDs. Prefer read-only operations. GOAL:\n"""+state["goal"]
   o=await self.llm.with_structured_output(PlanOut).ainvoke(prompt);steps=o.steps
  else:
   steps=[Step(objective="Inspect available information and produce evidence",agent="web")]
  return {**state,"task_ledger":TaskLedger(goal=state["goal"],steps=steps).model_dump(),
         "progress_ledger":ProgressLedger().model_dump(),"iteration":0}
 async def dispatch(self,state):
  t=TaskLedger.model_validate(state["task_ledger"]);p=ProgressLedger.model_validate(state["progress_ledger"])
  done={x.id for x in t.steps if x.status=="done"}
  run=[x for x in t.steps if x.status=="pending" and set(x.depends_on)<=done]
  if not run:return {**state,"next_agent":"finish"}
  s=run[0];s.status="running";s.attempts+=1;p.last_agent=s.agent
  return {**state,"task_ledger":t.model_dump(),"progress_ledger":p.model_dump(),"active_step":s.model_dump(),"next_agent":s.agent}
 async def review(self,state):
  t=TaskLedger.model_validate(state["task_ledger"]);p=ProgressLedger.model_validate(state["progress_ledger"])
  active=state["active_step"];res=state.get("last_result",{})
  for s in t.steps:
   if s.id==active["id"]:
    s.status="done" if res.get("ok") else "failed";s.result=str(res.get("output") or res.get("error"))
    (p.completed if res.get("ok") else p.failed).append(s.id)
  p.stall_count=0 if res.get("ok") else p.stall_count+1
  return {**state,"task_ledger":t.model_dump(),"progress_ledger":p.model_dump(),"iteration":state.get("iteration",0)+1}
 async def replan(self,state):
  t=TaskLedger.model_validate(state["task_ledger"]);t.revision+=1
  for s in t.steps:
   if s.status=="failed" and s.attempts<2:s.status="pending"
  return {**state,"task_ledger":t.model_dump()}
