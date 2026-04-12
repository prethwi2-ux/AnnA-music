"""Utility to auto-delete messages after a delay using a background task."""

import asyncio


async def _delete_after(msg, delay: int):
    await asyncio.sleep(delay)
    try:
        await msg.delete()
    except Exception:
        pass


def auto_delete(msg, delay: int = 8):
    """Schedule a message to be deleted after `delay` seconds (non-blocking)."""
    asyncio.create_task(_delete_after(msg, delay))
