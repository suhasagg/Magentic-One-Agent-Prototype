from langgraph.types import interrupt
from magentic.security.policy import Policy
class ToolGateway:
 def __init__(self):self.p=Policy();self.h={}
 def register(self,n,f):self.h[n]=f
 async def call(self,name,args):
  d=self.p.tool(name,args)
  if not d.allow:return {"ok":False,"error":d.reason}
  if d.approval:
   choice=interrupt({"type":"tool_approval","tool":name,"args":args,"reason":d.reason})
   if not (choice is True or isinstance(choice,dict) and choice.get("approve")):return {"ok":False,"error":"denied"}
  try:return {"ok":True,"output":await self.h[name](args)}
  except Exception as e:return {"ok":False,"error":type(e).__name__+":"+str(e)[:200]}
