from magentic.agents.base import Agent
class WebSurfer(Agent):
 name="web"
 async def run(self,s):
  step=s["active_step"];objective=step["objective"]
  # URL extraction is deterministic; production model can choose browser/search actions through structured tools.
  import re
  urls=re.findall(r'https?://[^\s]+',objective+" "+s.get("goal",""))
  if not urls:return {**s,"last_result":{"ok":False,"error":"No URL supplied; connect a search provider for discovery."}}
  r=await self.gateway.call("browser.fetch",{"url":urls[0].rstrip(".,)")})
  if r.get("ok"):
   ev={"source":urls[0],"agent":"web","excerpt":r["output"]["text"][:4000]}
   return {**s,"last_result":r,"evidence":[*s.get("evidence",[]),ev]}
  return {**s,"last_result":r}
