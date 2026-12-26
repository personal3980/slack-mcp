"""Use these functions directly in Python or as MCP tools at /mcp."""

import os
import ssl
from pathlib import Path

import certifi
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from slack_sdk.web.async_client import AsyncWebClient

load_dotenv(Path(__file__).with_name(".env"), interpolate=False)
CHANNEL = os.environ["SLACK_CHANNEL_ID"]
slack = AsyncWebClient(
    token=os.environ["SLACK_BOT_TOKEN"],
    ssl=ssl.create_default_context(cafile=certifi.where()),
)
mcp = FastMCP("Slack", stateless_http=True, json_response=True, log_level="WARNING")


@mcp.tool()
async def channel_info() -> dict:
    """Get the configured Slack channel and the bot's membership status."""
    channel = (await slack.conversations_info(channel=CHANNEL))["channel"]
    return {key: channel[key] for key in ("id", "name", "is_member")}


@mcp.tool()
async def read_messages(after: str = "") -> list[dict]:
    """Read recent human messages oldest first, optionally after a Slack timestamp."""
    history = await slack.conversations_history(channel=CHANNEL, oldest=after or None, limit=100)
    messages = []
    async for page in history:
        for msg in page["messages"]:
            if (
                msg.get("user")
                and msg.get("text")
                and not msg.get("bot_id")
                and not msg.get("subtype")
            ):
                messages.append({key: msg[key] for key in ("ts", "user", "text")})
        if not after:
            break
    return messages[::-1]


@mcp.tool()
async def reply(thread_ts: str, text: str) -> str:
    """Post a plain-text reply to a message in the configured channel."""
    result = await slack.chat_postMessage(
        channel=CHANNEL,
        thread_ts=thread_ts,
        text=text,
        mrkdwn=False,
        unfurl_links=False,
        unfurl_media=False,
    )
    return result["ts"]
