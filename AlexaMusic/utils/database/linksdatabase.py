# Copyright (C) 2025 by Alexa_Help @ Github, < https://github.com/TheTeamAlexa >

"""
AlexaMusic - Owner Custom Links Database
Stores configurable bot links in MongoDB so the owner can
update them at runtime without touching .env or config files.
"""

import config
from AlexaMusic.core.mongo import mongodb

linksdb = mongodb.owner_links

# All configurable link keys: key -> (label, description, example)
CONFIGURABLE_LINKS = {
    "SUPPORT_GROUP": (
        "💬 Support Group",
        "Telegram group for user support",
        "https://t.me/YourGroup",
    ),
    "SUPPORT_CHANNEL": (
        "📢 Support Channel",
        "Telegram announcements channel",
        "https://t.me/YourChannel",
    ),
    "GITHUB_REPO": (
        "🐙 GitHub Repo",
        "Public GitHub repository link",
        "https://github.com/user/repo",
    ),
    "UPSTREAM_REPO": (
        "🔁 Upstream Repo",
        "Upstream repository used for git updates",
        "https://github.com/user/repo",
    ),
    "START_IMG_URL": (
        "🖼️ Start Image",
        "Image shown in private /start message",
        "https://i.imgur.com/example.jpg",
    ),
    "PING_IMG_URL": (
        "📡 Ping Image",
        "Image shown in /ping response",
        "https://i.imgur.com/example.jpg",
    ),
}


async def get_link(key: str) -> str | None:
    """Get a custom link value from DB. Returns None if not set (use config default)."""
    doc = await linksdb.find_one({"key": key})
    return doc["value"] if doc else None


async def set_link(key: str, value: str) -> None:
    """Set a custom link value in DB and override it in config immediately."""
    await linksdb.update_one(
        {"key": key},
        {"$set": {"value": value, "key": key}},
        upsert=True,
    )
    # Apply immediately to config module so all running code gets the new value
    if hasattr(config, key):
        setattr(config, key, value)


async def delete_link(key: str) -> None:
    """Delete a custom link from DB (reverts to config/.env default)."""
    await linksdb.delete_one({"key": key})


async def get_all_links() -> dict:
    """Return all custom links as a key→value dict."""
    links = {}
    async for doc in linksdb.find({}):
        links[doc["key"]] = doc["value"]
    return links


async def reset_all_links() -> None:
    """Delete all custom links from DB."""
    await linksdb.drop()


async def load_and_apply_links() -> None:
    """
    Called at startup — loads all custom links from DB and overrides
    the corresponding config module attributes so all existing code picks
    them up automatically.
    """
    all_links = await get_all_links()
    for key, value in all_links.items():
        if hasattr(config, key):
            setattr(config, key, value)
