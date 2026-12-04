#!/usr/bin/env python3
"""Talk to the free, open-source Kinocut video MCP server (Apache-2.0) over the MCP protocol.

Kinocut runs locally (`kino --mcp`, stdio transport); this is a minimal MCP client so the reel
pipeline can call its tools: probing, scene detection, stabilisation, quality / publish checks.

  python scripts/kinocut_mcp.py list [filter]              # list tools (optionally filtered)
  python scripts/kinocut_mcp.py call <tool> '<json args>'   # call one tool, print the result

Needs the kinocut package (with its `mcp` dependency) in the Python that runs this script:
  python3 -m venv .venv-kinocut && .venv-kinocut/bin/pip install mcp-video
"""
import asyncio
import json
import shutil
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def server():
    kino = shutil.which("kino") or str(__import__("pathlib").Path(sys.executable).parent / "kino")
    return StdioServerParameters(command=kino, args=["--mcp"])


async def main(argv):
    async with stdio_client(server()) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            if argv[0] == "list":
                flt = argv[1].lower() if len(argv) > 1 else ""
                tools = (await s.list_tools()).tools
                for t in tools:
                    desc = (t.description or "").strip().splitlines()[0][:110]
                    if flt in t.name.lower() or flt in desc.lower():
                        print(f"{t.name:34s} {desc}")
                print(f"\n{len(tools)} tools", file=sys.stderr)
            elif argv[0] == "schema":
                for t in (await s.list_tools()).tools:
                    if t.name == argv[1]:
                        print(json.dumps(t.inputSchema, indent=1))
            elif argv[0] == "call":
                args = json.loads(argv[2]) if len(argv) > 2 else {}
                res = await s.call_tool(argv[1], args)
                for c in res.content:
                    print(getattr(c, "text", c))
                if res.isError:
                    sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:] or ["list"]))
