from pydantic import BaseModel
from magentic.agents.base import Agent
class Cmd(BaseModel):command:str
class ComputerTerminal(Agent):
 name="terminal"
 async def run(self,s):
  if self.llm:r=await self.llm.with_structured_output(Cmd).ainvoke("Produce one non-interactive shell command for: "+s["active_step"]["objective"])
  else:r=Cmd(command="python -m compileall -q .")
  out=await self.gateway.call("terminal.exec",{"command":r.command})
  return {**s,"last_result":out}
