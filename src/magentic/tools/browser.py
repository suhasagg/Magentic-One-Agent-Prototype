from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
class BrowserTool:
 def __init__(self,policy):self.policy=policy
 async def fetch(self,a):
  url=a["url"]
  if not self.policy.validate_url(url):raise ValueError("URL blocked by egress policy")
  async with async_playwright() as p:
   b=await p.chromium.launch(headless=True)
   ctx=await b.new_context(accept_downloads=False)
   page=await ctx.new_page();await page.goto(url,wait_until="domcontentloaded",timeout=15000)
   title=await page.title();html=await page.content();text=BeautifulSoup(html,"html.parser").get_text(" ",strip=True)[:30000]
   await b.close();return {"url":url,"title":title,"text":text}
