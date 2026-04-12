# Copyright (C) 2025 by Alexa_Help @ Github, < https://github.com/TheTeamAlexa >
# Subscribe On YT < Jankari Ki Duniya >. All rights reserved. © Alexa © Yukki.

"""
TheTeamAlexa is a project of Telegram bots with variety of purposes.
Copyright (c) 2021 ~ Present Team Alexa <https://github.com/TheTeamAlexa>

This program is free software: you can redistribute it and can modify
as you want or you can collabe if you have new ideas.
"""

import asyncio
from datetime import datetime, timedelta

from pyrogram import filters
from pyrogram.errors import FloodWait
from pyrogram.raw import types

import config
from config import adminlist, chatstats, clean, userstats
from pyrogram.enums import ChatMembersFilter
from strings import get_command
from AlexaMusic import app, userbot
from AlexaMusic.misc import SUDOERS
from AlexaMusic.utils.database import (
    get_active_chats,
    get_authuser_names,
    get_client,
    get_particular_top,
    get_served_chats,
    get_served_users,
    get_user_top,
    is_cleanmode_on,
    set_queries,
    update_particular_top,
    update_user_top,
)
from AlexaMusic.utils.decorators.language import language
from AlexaMusic.utils.formatters import alpha_to_int
from config import OWNER_ID

BROADCAST_COMMAND = get_command("BROADCAST_COMMAND")
AUTO_DELETE = config.CLEANMODE_DELETE_MINS
AUTO_SLEEP = 5
IS_BROADCASTING = False
cleanmode_group = 15


# ── Diagnostic: Test PM delivery ──────────────────────────────────────────────

@app.on_message(filters.command("pmtest") & filters.user(OWNER_ID))
async def pmtest(client, message):
    """Test if the bot can send PMs to the owner — run this to verify PM broadcast works."""
    owner_id = config.OWNER_ID
    try:
        await app.send_message(
            owner_id,
            "✅ **PM Test Successful!**\n\n"
            "The bot can send messages to your PM.\n"
            "`/broadcast -user` will work for users who have started the bot.",
        )
        await message.reply_text(
            "✅ **PM test passed!** Check your private chat with the bot."
        )
    except Exception as e:
        await message.reply_text(
            f"❌ **PM test failed!**\n\n"
            f"**Error:** `{type(e).__name__}: {e}`\n\n"
            "**Fix:** Open your PM with the bot and send /start first.\n"
            f"Link: `https://t.me/{app.username}`"
        )


# ── Diagnostic: Check DB user/chat counts ─────────────────────────────────────

@app.on_message(filters.command("dbcheck") & SUDOERS)
async def dbcheck(client, message):
    """Show how many users and chats are in the database."""
    m = await message.reply_text("🔍 Checking database...")
    users = await get_served_users()
    chats = await get_served_chats()
    await m.edit_text(
        f"📊 **Database Status**\n\n"
        f"👤 **Served users (PM-reachable):** `{len(users)}`\n"
        f"💬 **Served chats (groups):** `{len(chats)}`\n\n"
        f"ℹ️ Users are added when they send /start to the bot in PM.\n"
        f"Use `/pmtest` to verify PM delivery works for yourself."
    )



@app.on_raw_update(group=cleanmode_group)
async def clean_mode(client, update, users, chats):
    global IS_BROADCASTING
    if IS_BROADCASTING:
        return
    try:
        if not isinstance(update, types.UpdateReadChannelOutbox):
            return
    except Exception:
        return
    if users:
        return
    if chats:
        return
    message_id = update.max_id
    chat_id = int(f"-100{update.channel_id}")
    if not await is_cleanmode_on(chat_id):
        return

    # Skip the active now-playing control panel message
    active_panel = db.get(chat_id)
    if active_panel:
        try:
            mystic = active_panel[0].get("mystic")
            if mystic and mystic.id == message_id:
                return
        except Exception:
            pass

    if chat_id not in clean:
        clean[chat_id] = []
    time_now = datetime.now()
    put = {
        "msg_id": message_id,
        "timer_after": time_now + timedelta(minutes=AUTO_DELETE),
    }
    clean[chat_id].append(put)
    await set_queries(1)


@app.on_message(filters.command(BROADCAST_COMMAND) & SUDOERS)
@language
async def braodcast_message(client, message, _):
    global IS_BROADCASTING

    # ── Parse input ──────────────────────────────────────────────────────────
    query = None  # default: None means forward mode (reply used)
    x = y = None

    if message.reply_to_message:
        # Forward the replied message
        x = message.reply_to_message.id
        y = message.chat.id
    else:
        if len(message.command) < 2:
            return await message.reply_text(
                _["broad_5"]
                + "\n\n**Flags:**\n"
                + "`-user` → also broadcast to user PMs\n"
                + "`-nobot` → skip group broadcast\n"
                + "`-assistant` → broadcast via assistant accounts\n"
                + "`-pin` → pin in chats (silent)\n"
                + "`-pinloud` → pin with notification"
            )
        query = message.text.split(None, 1)[1]
        for flag in ["-pin", "-nobot", "-pinloud", "-assistant", "-user"]:
            query = query.replace(flag, "")
        query = query.strip()
        if not query:
            return await message.reply_text(_["broad_6"])

    IS_BROADCASTING = True

    # ── Broadcast to groups ───────────────────────────────────────────────────
    if "-nobot" not in message.text:
        sent = 0
        pin = 0
        failed = 0
        schats = await get_served_chats()
        chats = [int(chat["chat_id"]) for chat in schats]
        for i in chats:
            if i == config.LOG_GROUP_ID:
                continue
            try:
                if message.reply_to_message:
                    m = await app.forward_messages(i, y, x)
                else:
                    m = await app.send_message(i, text=query)
                if "-pin" in message.text:
                    try:
                        await m.pin(disable_notification=True)
                        pin += 1
                    except Exception:
                        pass
                elif "-pinloud" in message.text:
                    try:
                        await m.pin(disable_notification=False)
                        pin += 1
                    except Exception:
                        pass
                sent += 1
            except FloodWait as e:
                flood_time = int(e.value)
                if flood_time > 200:
                    failed += 1
                    continue
                await asyncio.sleep(flood_time)
            except Exception:
                failed += 1
                continue
        try:
            await message.reply_text(
                _["broad_1"].format(sent, pin)
                + (f"\n⚠️ Failed: {failed}" if failed else "")
            )
        except Exception:
            pass

    # ── Broadcast to user PMs ─────────────────────────────────────────────────
    if "-user" in message.text:
        susr = 0
        failed_users = 0
        error_samples = []  # Collect first 3 unique error types for diagnosis
        susers = await get_served_users()
        served_users = [int(user["user_id"]) for user in susers]

        if not served_users:
            try:
                await message.reply_text(
                    "⚠️ **No users found in database.**\n\n"
                    "Users are added when they send /start to the bot in PM.\n"
                    "Make sure your users have started the bot privately.\n\n"
                    "💡 **Tip:** Share this link with your users:\n"
                    f"`https://t.me/{app.username}?start=start`"
                )
            except Exception:
                pass
        else:
            progress = await message.reply_text(
                f"📢 Broadcasting to **{len(served_users)}** users in database..."
            )
            for i in served_users:
                try:
                    if message.reply_to_message:
                        await app.forward_messages(i, y, x)
                    else:
                        await app.send_message(i, text=query)
                    susr += 1
                except FloodWait as e:
                    flood_time = int(e.value)
                    if flood_time > 200:
                        failed_users += 1
                        continue
                    await asyncio.sleep(flood_time)
                    try:
                        if message.reply_to_message:
                            await app.forward_messages(i, y, x)
                        else:
                            await app.send_message(i, text=query)
                        susr += 1
                    except Exception as e2:
                        failed_users += 1
                        err = type(e2).__name__
                        if err not in error_samples and len(error_samples) < 3:
                            error_samples.append(f"`{err}` (uid:{i})")
                except Exception as e:
                    failed_users += 1
                    err = type(e).__name__
                    if err not in error_samples and len(error_samples) < 3:
                        error_samples.append(f"`{err}` (uid:{i})")

            result = _["broad_7"].format(susr)
            if failed_users:
                result += f"\n⚠️ Failed / blocked: **{failed_users}**"
            if error_samples:
                result += f"\n\n🔍 **Error samples:**\n" + "\n".join(error_samples)
                result += (
                    "\n\n**Common fixes:**\n"
                    "• `PeerIdInvalid` → User must send /start to bot in PM first\n"
                    "• `UserIsBlocked` → User has blocked the bot\n"
                    "• `InputUserDeactivated` → User's account is deleted"
                )
            try:
                await progress.edit_text(result)
            except Exception:
                pass

    # ── Broadcast via assistants ──────────────────────────────────────────────
    if "-assistant" in message.text:
        aw = await message.reply_text(_["broad_2"])
        text = _["broad_3"]
        from AlexaMusic.core.userbot import assistants

        for num in assistants:
            sent = 0
            client = await get_client(num)
            if client is None:
                continue
            async for dialog in client.get_dialogs():
                if dialog.chat.id == config.LOG_GROUP_ID:
                    continue
                try:
                    if message.reply_to_message:
                        await client.forward_messages(dialog.chat.id, y, x)
                    else:
                        await client.send_message(dialog.chat.id, text=query)
                    sent += 1
                except FloodWait as e:
                    flood_time = int(e.value)
                    if flood_time > 200:
                        continue
                    await asyncio.sleep(flood_time)
                except Exception:
                    continue
            text += _["broad_4"].format(num, sent)
        try:
            await aw.edit_text(text)
        except Exception:
            pass

    IS_BROADCASTING = False


async def auto_clean():
    while not await asyncio.sleep(AUTO_SLEEP):
        try:
            for chat_id in chatstats:
                for dic in chatstats[chat_id]:
                    vidid = dic["vidid"]
                    title = dic["title"]
                    chatstats[chat_id].pop(0)
                    spot = await get_particular_top(chat_id, vidid)
                    if spot:
                        spot = spot["spot"]
                        next_spot = spot + 1
                    else:
                        next_spot = 1
                    new_spot = {"spot": next_spot, "title": title}
                    await update_particular_top(chat_id, vidid, new_spot)
            for user_id in userstats:
                for dic in userstats[user_id]:
                    vidid = dic["vidid"]
                    title = dic["title"]
                    userstats[user_id].pop(0)
                    spot = await get_user_top(user_id, vidid)
                    if spot:
                        spot = spot["spot"]
                        next_spot = spot + 1
                    else:
                        next_spot = 1
                    new_spot = {"spot": next_spot, "title": title}
                    await update_user_top(user_id, vidid, new_spot)
        except Exception:
            continue
        try:
            for chat_id in list(clean.keys()):
                if chat_id == config.LOG_GROUP_ID:
                    continue
                to_delete = []
                remaining = []
                for x in clean[chat_id]:
                    if datetime.now() <= x["timer_after"]:
                        remaining.append(x)
                        continue
                    # Skip active now-playing panel
                    active = db.get(chat_id)
                    if active:
                        try:
                            mystic = active[0].get("mystic")
                            if mystic and mystic.id == x["msg_id"]:
                                remaining.append(x)
                                continue
                        except Exception:
                            pass
                    to_delete.append(x["msg_id"])
                # Delete expired messages
                for msg_id in to_delete:
                    try:
                        await app.delete_messages(chat_id, msg_id)
                    except FloodWait as e:
                        await asyncio.sleep(e.value)
                    except Exception:
                        pass
                clean[chat_id] = remaining
        except Exception:
            continue
        try:
            served_chats = await get_active_chats()
            for chat_id in served_chats:
                if chat_id not in adminlist:
                    adminlist[chat_id] = []
                    admins = app.get_chat_members(
                        chat_id, filter=ChatMembersFilter.ADMINISTRATORS
                    )
                    async for user in admins:
                        if user.privileges.can_manage_video_chats:
                            adminlist[chat_id].append(user.user.id)
                    authusers = await get_authuser_names(chat_id)
                    for user in authusers:
                        user_id = await alpha_to_int(user)
                        adminlist[chat_id].append(user_id)
        except Exception:
            continue


asyncio.create_task(auto_clean())
