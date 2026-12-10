import asyncio
import json
import sys
from pathlib import Path

from mcp.client import Client
from mcp.client.stdio import StdioServerParameters


SERVER_FILE = Path(__file__).resolve().parent / "flight_mcp_server.py"


async def check_seats_via_mcp(
    flight_number: str,
    passengers: int
) -> dict:
    """Ask the MCP server to check simulated seat availability."""

    server = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_FILE)],
    )

    async with Client(server) as client:
        result = await client.call_tool(
            "check_seat_availability",
            {
                "flight_id": flight_number,
                "passengers": passengers,
            },
        )

        if result.is_error:
            raise RuntimeError(
                f"MCP seat check failed: {result.content}"
            )

        data = result.structured_content

        if not isinstance(data, dict):
            for block in result.content:
                if getattr(block, "type", None) != "text":
                    continue

                try:
                    candidate = json.loads(block.text)
                except (json.JSONDecodeError, TypeError):
                    continue

                if isinstance(candidate, dict):
                    data = candidate
                    break

        if not isinstance(data, dict):
            raise RuntimeError(
                f"Unexpected MCP response: {result.content}"
            )

        required_fields = {
            "flight_number",
            "passengers",
            "available",
            "status",
        }

        if not required_fields.issubset(data):
            raise RuntimeError(
                f"Incomplete seat availability response: {data}"
            )

        return data


async def main():
    result = await check_seats_via_mcp("DL4455", 4)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    asyncio.run(main())