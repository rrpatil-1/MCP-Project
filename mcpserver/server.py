from typing import Any
import httpx
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base

# intitialize fastmcp server
mcp = FastMCP(
    "weather",
    host="0.0.0.0",
    port=8000,)

#variables
NWS_API_BASE = "https://api.weather.gov"
USER_AGENT= "weather-app/1.0"


@mcp.resource("echo://{message}")
def echo_resource(message: str) -> str:
    """Echo a message as a resource"""
    return f"Resource echo: {message}"

async def make_nsw_request(url:str)->dict[str,Any] | None:
    """Make a request to NSW with proper error handling"""
    headers = {
        "User-Agent":USER_AGENT,
        "Accept":"application/geo+json"
    }
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url,headers=headers,timeout=30.0)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None
        

def format_alert(fetaure:dict)->str:
      """Format an alert feature into a readable string."""
      prop = fetaure["properties"]
      return f""" 
        Event:{prop.get('event','Unknown')},
        Area:{prop.get('areaDesc','Unknown')},
        Severity:{prop.get('severity','Unknown')},
        Description:{prop.get('description','No description available')},
        Instruction:{prop.get('instruction','No instructions Provided')}

      """

@mcp.tool()
async def get_alert(state:str)->str:
     """Get weather alerts for a US state.

    Args:
        state: Two-letter US state code (e.g. CA, NY)
    """
     url = f"{NWS_API_BASE}/alerts/active/area/{state}"
     data = await make_nsw_request(url)
     if not data or "features" not in data:
      return f"Unable to fetch alerts or no alerts found."
     
     if not data["features"]:
         return f"No active alerts for {state}."
     
     alerts = [format_alert(feature) for feature in data['features']]
     return "\n---\n".join(alerts)


@mcp.tool()
async def get_forcast(latitude:float,longitude:float)->str:
    """Get the weather forecast for a specific latitude and longitude.

    Args:
        latitude: Latitude of the location.
        longitude: Longitude of the location.
    """
    point_url = f"{NWS_API_BASE}/points/{latitude},{longitude}"
    point_data = make_nsw_request(point_url)

    if not point_data:
        return "Unable to fetch forecast data for this location."
    
    forcast_url = point_data["properties"]["forecast"]

    forcast_data = await make_nsw_request(forcast_url)

    periods = forcast_data["properties"]["periods"]

    forcasts = []

    for period in periods[:5]:
        forcast = f"""
        {period['name']}:Temperature: {period['temperature']}°{period['temperatureUnit']}
Wind: {period['windSpeed']} {period['windDirection']}
Forecast: {period['detailedForecast']}
"""
        forcasts.append(forcast)

    return "\n---\n".join(forcasts)


if __name__ == "__main__":
    transport = "sse"
    if transport == "stdio":
        print("Starting MCP server with stdio transport...")
        mcp.run(transport="stdio")
    elif transport == "sse":
        print("Starting MCP server with SSE transport...")
        mcp.run(transport="sse")
    else:
        raise ValueError("Invalid transport type. Use 'stdio' or 'sse'.")
    