from magentic.agents.base import Agent
class FileSurfer(Agent):
 name="file"
 async def run(self,s):
  import re
  obj=s["active_step"]["objective"];m=re.search(r'[\w./-]+\.(?:md|txt|json|py|csv|yaml|yml)',obj)
  if m:r=await self.gateway.call("file.read",{"path":m.group(0)})
  else:r=await self.gateway.call("file.list",{"path":"."})
  return {**s,"last_result":r}
