class Verifier:
 async def run(self,s):
  t=s.get("task_ledger",{});steps=t.get("steps",[])
  complete=bool(steps) and all(x["status"]=="done" for x in steps)
  evidence=len(s.get("evidence",[]));artifacts=len(s.get("artifacts",[]))
  return {**s,"verification":{"complete":complete,"evidence_count":evidence,"artifact_count":artifacts}}
