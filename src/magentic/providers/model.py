import os
def openai_model():
 from langchain_openai import ChatOpenAI
 return ChatOpenAI(model=os.getenv("MODEL_NAME","gpt-5-mini"),temperature=0)
