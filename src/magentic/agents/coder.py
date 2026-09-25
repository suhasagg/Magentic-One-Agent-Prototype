from pydantic import BaseModel
from magentic.agents.base import Agent
class CodeOut(BaseModel):language:str="python";code:str;explanation:str
class Coder(Agent):
 name="coder"
 async def run(self,s):
  if not self.llm:return {**s,"last_result":{"ok":False,"error":"Coder requires configured LLM"}}
  evidence="\n".join(x.get("excerpt","") for x in s.get("evidence",[])[:5])
  r=await self.llm.with_structured_output(CodeOut).ainvoke(
   "Write minimal, testable code for the objective. Never include secrets. OBJECTIVE:\n"+s["active_step"]["objective"]+"\nEVIDENCE:\n"+evidence)
  path="generated/solution.py" if r.language.lower()=="python" else "generated/solution.txt"
  out=await self.gateway.call("file.write",{"path":path,"text":r.code})
  return {**s,"last_result":out,"artifacts":[*s.get("artifacts",[]),{"path":path,"explanation":r.explanation}]}
