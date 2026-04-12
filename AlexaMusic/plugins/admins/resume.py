from pyrogram import filters
from pyrogram.types import Message

from config import BANNED_USERS
from strings import get_command
from AlexaMusic import app
from AlexaMusic.core.call import Alexa
from AlexaMusic.utils.database import is_music_playing, music_on
from AlexaMusic.utils.decorators import AdminRightsCheck
from AlexaMusic.utils.autodelete import auto_delete

RESUME_COMMAND = get_command("RESUME_COMMAND")


@app.on_message(filters.command(RESUME_COMMAND) & filters.group & ~BANNED_USERS)
@AdminRightsCheck
async def resume_com(cli, message: Message, _, chat_id):
    if len(message.command) != 1:
        return await message.reply_text(_["general_2"])
    if await is_music_playing(chat_id):
        return await message.reply_text(_["admin_3"], disable_web_page_preview=True)
    await music_on(chat_id)
    await Alexa.resume_stream(chat_id)
    reply = await message.reply_text(
        _["admin_4"].format(message.from_user.mention), disable_web_page_preview=True
    )
    auto_delete(message, delay=5)
    auto_delete(reply, delay=8)
