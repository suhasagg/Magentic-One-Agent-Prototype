import asyncio,os
class TerminalTool:
 """Local reference executor. Production deployment MUST run this behind an isolated container/microVM worker."""
 def __init__(self,workspace,timeout=20):self.workspace=workspace;self.timeout=timeout
 async def exec(self,a):
  proc=await asyncio.create_subprocess_exec("/bin/sh","-lc",a["command"],cwd=self.workspace,
   stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.PIPE,env={"PATH":os.environ.get("PATH","")})
  try:o,e=await asyncio.wait_for(proc.communicate(),self.timeout)
  except asyncio.TimeoutError:proc.kill();await proc.wait();raise TimeoutError("command deadline")
  return {"code":proc.returncode,"stdout":o.decode(errors="replace")[:50000],"stderr":e.decode(errors="replace")[:20000]}
