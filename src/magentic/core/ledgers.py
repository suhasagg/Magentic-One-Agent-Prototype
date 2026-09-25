from magentic.core.models import TaskLedger,ProgressLedger,Step
class LedgerService:
 def new(self,goal,steps):return TaskLedger(goal=goal,steps=steps),ProgressLedger()
 def runnable(self,t:TaskLedger):
  done={s.id for s in t.steps if s.status=="done"}
  return [s for s in t.steps if s.status=="pending" and set(s.depends_on)<=done]
 def mark(self,t,p,step_id,ok,result,evidence=[]):
  for s in t.steps:
   if s.id==step_id:
    s.status="done" if ok else "failed";s.result=result;s.evidence.extend(evidence)
    (p.completed if ok else p.failed).append(step_id);p.stall_count=0 if ok else p.stall_count+1
  return t,p
