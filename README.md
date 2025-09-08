# MCP Project

A modular weather information service using [MCP](https://github.com/microsoft/mcp) (Model Context Protocol). This project provides weather alerts and forecasts via a FastMCP server, with both HTTP SSE and stdio transports, and includes client scripts for interactive and programmatic use.

## Features

- **Weather Alerts**: Get active weather alerts for any US state.
- **Forecasts**: Retrieve 5-period weather forecasts for any latitude/longitude.
- **Echo Resource**: Simple echo endpoint for testing.
- **MCP Integration**: Exposes tools and resources via MCP for easy agent and client integration.
- **Interactive Chat Agent**: Chat with the weather agent using [LangChain Groq](https://python.langchain.com/docs/integrations/llms/groq).

## Project Structure

```
weather/
├── hello.py                # Simple Groq LLM test
├── pyproject.toml          # Project dependencies
├── .env                    # API keys (not committed)
├── server/
│   ├── weather.py          # FastMCP weather server (stdio transport)
│   ├── client.py           # Interactive MCP chat client
│   ├── weather.json        # MCP server config
├── mcpserver/
│   ├── server.py           # FastMCP weather server (SSE transport)
│   ├── client-sse.py       # SSE client example
│   ├── client-std.py       # stdio client example
│   ├── requirements.txt    # MCP server dependencies
│   ├── Dockerfile          # Containerization
```

## Setup

### 1. Install Python

Requires Python **3.13** (see [.python-version](.python-version)).

### 2. Install Dependencies

```sh
pip install -r mcpserver/requirements.txt
pip install -r pyproject.toml
```

Or use [uv](https://github.com/astral-sh/uv):

```sh
uv pip install -r mcpserver/requirements.txt
uv pip install -r pyproject.toml
```

### 3. Set Environment Variables

Create a `.env` file with your [Groq API key](https://console.groq.com/keys):

```
GROQ_API_KEY=your_groq_api_key_here
```

### 4. Run the MCP Weather Server

#### Option 1: SSE Transport (recommended for HTTP clients)

```sh
cd mcpserver
uv run server.py
```

#### Option 2: Stdio Transport

```sh
python server/weather.py
```

### 5. Run a Client

#### Interactive Chat Agent

```sh
python server/client.py
```

#### Programmatic Client (SSE)

```sh
python mcpserver/client-sse.py
```

#### Programmatic Client (Stdio)

```sh
python mcpserver/client-std.py
```

## Usage

- **Get Weather Alerts**: Use the `get_alert` tool with a US state code (e.g., "CA").
- **Get Forecast**: Use the `get_forcast` tool with latitude and longitude.
- **Echo**: Use the `echo://{message}` resource.

## Example

```
You: What are the weather alerts for CA?
Assistant: [Weather alerts output]
```

## Deployment using Docker

Build and run the server in a container:

```sh
cd mcpserver
docker build -t weather-mcp .
docker run -p 8000:8000 weather-mcp
```

## Configuration

Edit [`server/weather.json`](server/weather.json) to customize the MCP server command and arguments.

## License

MIT License

---

**Note:** This project uses the [National Weather Service API](https://www.weather.gov/documentation/services-web-api). Please