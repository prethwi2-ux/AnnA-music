# Copyright (C) 2025 by Alexa_Help @ Github, < https://github.com/TheTeamAlexa >

"""
Owner Links Management Plugin
Lets the bot owner configure all bot links (support group, channel,
GitHub repo, images, etc.) via an inline Telegram panel — no server
access or .env edit needed.

Commands (Owner only):
  /links  — Open the link management panel
"""

import config
from pyrogram import filters
from pyrogram.types import (
    CallbackQuery,
    ForceReply,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from AlexaMusic import app
from AlexaMusic.utils.database.linksdatabase import (
    CONFIGURABLE_LINKS,
    delete_link,
    get_all_links,
    get_link,
    load_and_apply_links,
    reset_all_links,
    set_link,
)

# In-memory state: user_id → key being edited
_awaiting_link: dict[int, str] = {}


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _current_value(key: str) -> str:
    """Return the current live value (DB override or config default)."""
    return getattr(config, key, None) or "Not set"


async def _links_panel_text(links_data: dict) -> str:
    text = "**🔗 Bot Links Configuration**\n\n"
    for key, (label, desc, _) in CONFIGURABLE_LINKS.items():
        is_custom = key in links_data
        current = links_data.get(key) or getattr(config, key, None)
        icon = "✏️" if is_custom else "⚙️"
        if current:
            text += f"{icon} **{label}**\n`{current}`\n\n"
        else:
            text += f"⚠️ **{label}** — _Not configured_\n\n"
    text += "_Tap a button below to edit any link._"
    return text


def _links_panel_markup(links_data: dict) -> InlineKeyboardMarkup:
    buttons = []
    keys = list(CONFIGURABLE_LINKS.keys())
    # Two buttons per row
    for i in range(0, len(keys), 2):
        row = []
        for key in keys[i : i + 2]:
            label, _, _ = CONFIGURABLE_LINKS[key]
            is_custom = key in links_data
            prefix = "✏️" if is_custom else "➕"
            row.append(
                InlineKeyboardButton(
                    text=f"{prefix} {label}",
                    callback_data=f"ownerlink_edit_{key}",
                )
            )
        buttons.append(row)
    # Bottom row
    buttons.append(
        [
            InlineKeyboardButton(
                text="🔄 Reset All to Defaults",
                callback_data="ownerlink_resetall",
            ),
            InlineKeyboardButton(
                text="✖️ Close",
                callback_data="ownerlink_close",
            ),
        ]
    )
    return InlineKeyboardMarkup(buttons)


# ─── /links Command ───────────────────────────────────────────────────────────

@app.on_message(filters.command("links") & filters.user(config.OWNER_ID) & filters.private)
async def links_panel_cmd(client, message: Message):
    links_data = await get_all_links()
    text = await _links_panel_text(links_data)
    await message.reply_text(
        text,
        reply_markup=_links_panel_markup(links_data),
        disable_web_page_preview=True,
    )


# ─── Inline Panel Callback: Open from /start Owner Button ─────────────────────

@app.on_callback_query(
    filters.regex(r"^ownerlinks_panel$") & filters.user(config.OWNER_ID)
)
async def links_panel_cb(client, callback_query: CallbackQuery):
    links_data = await get_all_links()
    text = await _links_panel_text(links_data)
    await callback_query.edit_message_text(
        text,
        reply_markup=_links_panel_markup(links_data),
        disable_web_page_preview=True,
    )
    await callback_query.answer()


# ─── Inline Panel Callback: Edit a Link ───────────────────────────────────────

@app.on_callback_query(
    filters.regex(r"^ownerlink_edit_(.+)$") & filters.user(config.OWNER_ID)
)
async def edit_link_cb(client, callback_query: CallbackQuery):
    key = callback_query.matches[0].group(1)
    if key not in CONFIGURABLE_LINKS:
        return await callback_query.answer("❌ Unknown link key!", show_alert=True)

    label, desc, example = CONFIGURABLE_LINKS[key]
    current = getattr(config, key, None) or "Not set"
    _awaiting_link[callback_query.from_user.id] = key

    await callback_query.message.reply_text(
        f"**✏️ Editing: {label}**\n\n"
        f"📌 **Description:** {desc}\n"
        f"💡 **Current value:** `{current}`\n\n"
        f"Send the new URL now.\n"
        f"_Example:_ `{example}`\n\n"
        f"↩️ Send /cancel to cancel.",
        reply_markup=ForceReply(selective=True),
        disable_web_page_preview=True,
    )
    await callback_query.answer(f"Now editing: {label}")


# ─── Inline Panel Callback: Delete a specific link ────────────────────────────

@app.on_callback_query(
    filters.regex(r"^ownerlink_del_(.+)$") & filters.user(config.OWNER_ID)
)
async def delete_link_cb(client, callback_query: CallbackQuery):
    key = callback_query.matches[0].group(1)
    if key not in CONFIGURABLE_LINKS:
        return await callback_query.answer("❌ Unknown link key!", show_alert=True)

    await delete_link(key)
    # Restore the config value from env (reload)
    from dotenv import dotenv_values
    import os
    env_vals = dotenv_values(os.path.join(os.path.dirname(__file__), '../../../../.env'))
    orig = env_vals.get(key)
    if orig and hasattr(config, key):
        setattr(config, key, orig)

    label = CONFIGURABLE_LINKS[key][0]
    links_data = await get_all_links()
    text = await _links_panel_text(links_data)
    await callback_query.edit_message_text(
        text,
        reply_markup=_links_panel_markup(links_data),
        disable_web_page_preview=True,
    )
    await callback_query.answer(f"✅ {label} reset to default.", show_alert=False)


# ─── Inline Panel Callback: Reset All Links ───────────────────────────────────

@app.on_callback_query(
    filters.regex(r"^ownerlink_resetall$") & filters.user(config.OWNER_ID)
)
async def reset_all_links_cb(client, callback_query: CallbackQuery):
    await reset_all_links()
    # Reload all original values from .env
    from dotenv import dotenv_values
    import os
    env_vals = dotenv_values(os.path.join(os.path.dirname(__file__), '../../../../.env'))
    for key in CONFIGURABLE_LINKS:
        orig = env_vals.get(key)
        if hasattr(config, key):
            setattr(config, key, orig)  # None if not in .env, which is fine

    links_data = await get_all_links()
    text = await _links_panel_text(links_data)
    await callback_query.edit_message_text(
        text,
        reply_markup=_links_panel_markup(links_data),
        disable_web_page_preview=True,
    )
    await callback_query.answer("✅ All links reset to .env defaults!", show_alert=True)


# ─── Inline Panel Callback: Close ─────────────────────────────────────────────

@app.on_callback_query(
    filters.regex(r"^ownerlink_close$") & filters.user(config.OWNER_ID)
)
async def close_links_cb(client, callback_query: CallbackQuery):
    try:
        await callback_query.message.delete()
    except Exception:
        pass
    await callback_query.answer("✖️ Closed.")


# ─── Message Handler: Owner Sends New URL ─────────────────────────────────────

@app.on_message(
    filters.private & filters.user(config.OWNER_ID) & filters.text,
    group=-5,  # Higher priority than default handlers
)
async def handle_link_input(client, message: Message):
    user_id = message.from_user.id
    if user_id not in _awaiting_link:
        return  # Not waiting for input, let other handlers run

    # Handle cancel
    if message.text.strip().lower() in ("/cancel", "cancel"):
        _awaiting_link.pop(user_id, None)
        return await message.reply_text("❌ Cancelled. No changes made.")

    # Ignore other commands
    if message.text.startswith("/"):
        return

    key = _awaiting_link[user_id]
    value = message.text.strip()

    # URL validation
    if not value.startswith(("https://", "http://", "tg://")):
        return await message.reply_text(
            "⚠️ **Invalid URL.**\n\n"
            "Please send a valid URL starting with `https://`, `http://`, or `tg://`.\n\n"
            "Or send /cancel to cancel.",
        )

    # Save to DB and apply to live config
    await set_link(key, value)
    _awaiting_link.pop(user_id, None)

    label = CONFIGURABLE_LINKS[key][0]
    links_data = await get_all_links()
    text = await _links_panel_text(links_data)

    await message.reply_text(
        f"✅ **{label}** updated successfully!\n\n"
        f"New value: `{value}`\n\n"
        f"The link is now live — no restart needed.",
        disable_web_page_preview=True,
    )
    # Show updated panel
    await message.reply_text(
        text,
        reply_markup=_links_panel_markup(links_data),
        disable_web_page_preview=True,
    )
