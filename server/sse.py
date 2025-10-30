import openai
import os
from dotenv import load_dotenv
load_dotenv()   

client = openai.OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

response = client.responses.create(
    model="openai/gpt-oss-120b",
    input="What is weather in Texas?",
    tools=[
        {
            "type": "mcp",
            "server_label": "weather",
            "server_url": "http://localhost:8000/sse",
        }
    ]
)

print(response)