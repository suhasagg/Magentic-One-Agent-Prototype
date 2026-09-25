from dataclasses import dataclass
from urllib.parse import urlparse
import ipaddress,socket
@dataclass(frozen=True)
class Decision:allow:bool;approval:bool;reason:str
class Policy:
 destructive={"file.write","terminal.exec","browser.submit","browser.download"}
 def tool(self,name,args):
  if name=="terminal.exec":
   cmd=args.get("command","")
   bad=["rm -rf","mkfs","shutdown","reboot",":(){","curl | sh","wget | sh"]
   if any(x in cmd.lower() for x in bad):return Decision(False,False,"dangerous command")
  return Decision(True,name in self.destructive,"mutation requires approval")
 def validate_url(self,url):
  u=urlparse(url)
  if u.scheme not in ("http","https"):return False
  try:
   for info in socket.getaddrinfo(u.hostname,None):
    ip=ipaddress.ip_address(info[4][0])
    if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:return False
  except Exception:return False
  return True
