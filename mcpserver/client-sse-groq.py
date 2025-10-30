"""
Groq Client connecting to Remote SSE MCP Server
Install: pip install groq mcp httpx httpx-sse
"""

import os
import json
import asyncio
from groq import Groq
from mcp import ClientSession
from mcp.client.sse import sse_client
from dotenv import load_dotenv
load_dotenv()
# Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL")

class GroqMCPClient:
    def __init__(self, groq_api_key: str, mcp_server_url: str):
        self.groq_client = Groq(api_key=groq_api_key)
        self.mcp_server_url = mcp_server_url
        self.mcp_session = None
        
    async def connect_to_mcp(self):
        """Connect to the remote MCP server"""
        print(f"🔌 Connecting to MCP server at {self.mcp_server_url}...")
        
        # Use SSE client to connect to remote server
        async with sse_client(self.mcp_server_url) as (read, write):
            async with ClientSession(read, write) as session:
                # Initialize connection
                await session.initialize()
                self.mcp_session = session
                
                # List available tools
                tools_list = await session.list_tools()
                print(f"✅ Connected! Found {len(tools_list.tools)} tools:")
                for tool in tools_list.tools:
                    print(f"   - {tool.name}: {tool.description}")
                print()
                
                return session
    
    def convert_mcp_tools_to_groq(self, mcp_tools):
        """Convert MCP tool format to Groq function calling format"""
        groq_tools = []
        
        for tool in mcp_tools:
            groq_tool = {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.inputSchema
                }
            }
            groq_tools.append(groq_tool)
        
        return groq_tools
    
    async def call_mcp_tool(self, tool_name: str, arguments: dict):
        """Call a tool on the MCP server"""
        print(f"  🔧 Calling MCP tool: {tool_name}")
        print(f"  📝 Arguments: {json.dumps(arguments, indent=4)}")
        
        result = await self.mcp_session.call_tool(tool_name, arguments=arguments)
        result_text = result.content[0].text
        
        print(f"  ✅ Result: {result_text}\n")
        return result_text
    
    async def chat(self, user_message: str, model: str = "llama-3.3-70b-versatile"):
        """Chat with Groq using MCP tools"""
        
        async with sse_client(self.mcp_server_url) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                self.mcp_session = session
                
                # Get available tools from MCP server
                tools_list = await session.list_tools()
                groq_tools = self.convert_mcp_tools_to_groq(tools_list.tools)
                
                print(f"💬 User: {user_message}\n")
                
                messages = [
                    {"role": "user", "content": user_message}
                ]
                
                # First Groq API call
                response = self.groq_client.chat.completions.create(
                    model=model,
                    messages=messages,
                    tools=groq_tools,
                    tool_choice="auto",
                    max_tokens=4096
                )
                
                response_message = response.choices[0].message
                tool_calls = response_message.tool_calls
                
                # Handle tool calls
                if tool_calls:
                    print(f"🤖 Groq wants to use {len(tool_calls)} tool(s):\n")
                    
                    # Add assistant's message to history
                    messages.append(response_message)
                    
                    # Execute each tool call via MCP
                    for tool_call in tool_calls:
                        function_name = tool_call.function.name
                        function_args = json.loads(tool_call.function.arguments)
                        
                        # Call the MCP tool
                        function_response = await self.call_mcp_tool(
                            function_name, 
                            function_args
                        )
                        
                        # Add tool response to messages
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "name": function_name,
                            "content": function_response
                        })
                    
                    # Second Groq API call with tool results
                    print("🔄 Getting final response from Groq...\n")
                    second_response = self.groq_client.chat.completions.create(
                        model=model,
                        messages=messages
                    )
                    
                    final_message = second_response.choices[0].message.content
                else:
                    final_message = response_message.content
                
                print(f"🤖 Groq: {final_message}\n")
                return final_message

async def main():
    """Main function demonstrating different use cases"""
    
    client = GroqMCPClient(GROQ_API_KEY, MCP_SERVER_URL)
    
    # Test queries
    queries = [
        "What's the weather in Texas?",
        "what are active weather alerts in California?",
    ]
    
    print("=" * 80)
    print("🚀 Groq + Remote MCP Server Demo")
    print("=" * 80)
    print()
    
    for i, query in enumerate(queries, 1):
        print(f"\n{'=' * 80}")
        print(f"Example {i}/{len(queries)}")
        print(f"{'=' * 80}\n")
        
        await client.chat(query)
        
        if i < len(queries):
            print("\n⏳ Waiting 2 seconds before next query...\n")
            await asyncio.sleep(2)
    
    print("=" * 80)
    print("✅ Demo completed!")
    print("=" * 80)

async def interactive_mode():
    """Interactive chat mode"""
    
    client = GroqMCPClient(GROQ_API_KEY, MCP_SERVER_URL)
    
    print("=" * 80)
    print("🤖 Interactive Groq + MCP Chat")
    print("=" * 80)
    print("Type 'quit' or 'exit' to end the session\n")
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye!")
                break
            
            if not user_input:
                continue
            
            print()
            await client.chat(user_input)
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")

if __name__ == "__main__":
    # Choose mode
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "interactive":
        # Interactive mode
        asyncio.run(interactive_mode())
    else:
        # Demo mode
        asyncio.run(main())