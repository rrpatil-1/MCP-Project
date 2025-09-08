from langchain_groq import ChatGroq

from dotenv import load_dotenv
import os
load_dotenv()  # load environment variables from .env

api_key=os.getenv("GROQ_API_KEY")

client = ChatGroq(
    api_key=api_key,
    model="qwen/qwen3-32b",
    max_retries=15,
    )
res = client.invoke("Hi Groq")
print(res)
