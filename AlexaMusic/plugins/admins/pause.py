from pyrogram import filters
from pyrogram.types import Message

from config import BANNED_USERS
from strings import get_command
from AlexaMusic import app
from AlexaMusic.core.call import Alexa
from AlexaMusic.utils.database import is_music_playing, music_off
from AlexaMusic.utils.decorators import AdminRightsCheck
from AlexaMusic.utils.autodelete import auto_delete

PAUSE_COMMAND = get_command("PAUSE_COMMAND")


@app.on_message(filters.command(PAUSE_COMMAND) & filters.group & ~BANNED_USERS)
@AdminRightsCheck
async def pause_admin(cli, message: Message, _, chat_id):
    if len(message.command) != 1:
        return await message.reply_text(_["general_2"])
    if not await is_music_playing(chat_id):
        return await message.reply_text(_["admin_1"], disable_web_page_preview=True)
    await music_off(chat_id)
    await Alexa.pause_stream(chat_id)
    reply = await message.reply_text(
        _["admin_2"].format(message.from_user.mention), disable_web_page_preview=True
    )
    auto_delete(message, delay=5)
    auto_delete(reply, delay=8)
