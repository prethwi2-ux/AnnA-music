from pyrogram import filters
from pyrogram.types import Message

from config import BANNED_USERS
from strings import get_command
from AlexaMusic import app
from AlexaMusic.core.call import Alexa
from AlexaMusic.utils.database import set_loop
from AlexaMusic.utils.decorators import AdminRightsCheck
from AlexaMusic.utils.autodelete import auto_delete

STOP_COMMAND = get_command("STOP_COMMAND")


@app.on_message(filters.command(STOP_COMMAND) & filters.group & ~BANNED_USERS)
@AdminRightsCheck
async def stop_music(cli, message: Message, _, chat_id):
    if len(message.command) != 1:
        return await message.reply_text(_["general_2"])
    await Alexa.stop_stream(chat_id)
    await set_loop(chat_id, 0)
    reply = await message.reply_text(
        _["admin_9"].format(message.from_user.mention), disable_web_page_preview=True
    )
    auto_delete(message, delay=5)
    auto_delete(reply, delay=8)
