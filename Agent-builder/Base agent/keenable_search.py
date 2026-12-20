"""Keenable MCP search with process-local, thread-safe round-robin credentials."""
from __future__ import annotations

import asyncio
import json
import os
import threading
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env", override=False)

_key_lock = threading.Lock()
_next_key = 0
KEY_ENV_NAMES = ("KEENABLE_API_KEY_1", "KEENABLE_API_KEY_2", "KEENABLE_API_KEY_3")
MCP_URL = "https://api.keenable.ai/mcp"


def _next_api_key() -> str:
    global _next_key
    keys = [os.environ.get(name, "").strip() for name in KEY_ENV_NAMES]
    keys = [key for key in keys if key]
    if not keys:
        raise ValueError("Configure KEENABLE_API_KEY_1, KEENABLE_API_KEY_2, and KEENABLE_API_KEY_3.")
    with _key_lock:
        key = keys[_next_key % len(keys)]
        _next_key += 1
    return key


async def _search(api_key: str, query: str, max_results: int) -> dict[str, Any]:
    from mcp import ClientSession
    from mcp.client.streamable_http import streamablehttp_client

    async with streamablehttp_client(
        MCP_URL, headers={"X-API-Key": api_key}, timeout=30, sse_read_timeout=45,
    ) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            response = await session.call_tool("search_web_pages", {
                "query": query, "max_results": max_results,
                "snippet_max_length": 700, "output_format": "json",
            })
            if response.isError:
                raise RuntimeError("Keenable returned a tool error.")
            if response.structuredContent is not None:
                return {**response.structuredContent, "_usage": response.meta.get("keenable/usage") if response.meta else None}
            for block in response.content:
                if block.type == "text":
                    return {**json.loads(block.text), "_usage": response.meta.get("keenable/usage") if response.meta else None}
            raise ValueError("Keenable returned no search payload.")


def web_search(query: str, max_results: int = 5) -> dict[str, Any]:
    """Use the next key once per search, including searches that fail.

    MCP initialization and search share that key. No hidden retries or fallback.
    The cycle starts at key 1 whenever the Python process starts.
    """
    query = query.strip()
    if not query:
        return {"ok": False, "error": "query must not be empty"}
    max_results = max(1, min(int(max_results), 10))
    try:
        api_key = _next_api_key()
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    try:
        payload = asyncio.run(asyncio.wait_for(_search(api_key, query, max_results), timeout=60))
        rows = payload.get("results")
        if not isinstance(rows, list):
            raise ValueError("Malformed search results")
        results = [{"title": str(row.get("title") or ""),
                    "url": str(row.get("url") or ""),
                    "description": str(row.get("snippet") or row.get("description") or "")}
                   for row in rows[:max_results] if isinstance(row, dict)]
        return {"ok": True, "query": query, "result_count": len(results), "results": results, "usage": payload.get("_usage")}
    except Exception as exc:
        # SDK exceptions can contain request details; never return their raw text.
        return {"ok": False, "error": f"Keenable search failed ({type(exc).__name__}). Check connectivity, credentials, and quota."}
