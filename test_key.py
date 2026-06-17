import os
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv(override=True)
key = os.getenv("OPENAI_API_KEY")

try:
    llm = ChatOpenAI(model="gpt-4.1-mini", openai_api_key=key)
    res = llm.invoke("Hi")
    print(f"Success: {res.content}")
except Exception as e:
    print(f"Failed: {e}")
