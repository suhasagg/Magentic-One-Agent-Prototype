from pathlib import Path
class FileTool:
 def __init__(self,workspace):self.root=Path(workspace).resolve();self.root.mkdir(parents=True,exist_ok=True)
 def safe(self,p):
  x=(self.root/p).resolve()
  if self.root not in x.parents and x!=self.root:raise PermissionError("path escape")
  return x
 async def list(self,a):return [str(x.relative_to(self.root)) for x in self.safe(a.get("path",".")).iterdir()][:500]
 async def read(self,a):
  p=self.safe(a["path"]);return {"path":a["path"],"text":p.read_text(errors="replace")[:100000]}
 async def write(self,a):
  p=self.safe(a["path"]);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(a["text"]);return {"path":a["path"],"bytes":p.stat().st_size}
