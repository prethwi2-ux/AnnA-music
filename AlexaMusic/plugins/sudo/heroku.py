# Copyright (C) 2025 by Alexa_Help @ Github, < https://github.com/TheTeamAlexa >
# Heroku plugin — Disabled (not running on Heroku)
# This bot is deployed on Railway. Heroku-specific commands are not available.

from pyrogram import filters
from AlexaMusic import app
from AlexaMusic.misc import SUDOERS
from strings import get_command

UPDATE_COMMAND = get_command("UPDATE_COMMAND")
REPO_COMMAND = get_command("REPO_COMMAND")
SETVAR_COMMAND = get_command("SETVAR_COMMAND")
DELVAR_COMMAND = get_command("DELVAR_COMMAND")
GETVAR_COMMAND = get_command("GETVAR_COMMAND")
RESTART_COMMAND = get_command("RESTART_COMMAND")


_NOT_HEROKU = (
    "⚠️ **Not on Heroku**\n\n"
    "This bot is running on **Railway**. "
    "Heroku-specific commands (`update`, `setvar`, `getvar`, `restart`) are not supported.\n\n"
    "To update config variables, use the Railway dashboard."
)


@app.on_message(filters.command(UPDATE_COMMAND) & SUDOERS)
async def update_heroku(client, message):
    await message.reply_text(_NOT_HEROKU)


@app.on_message(filters.command(SETVAR_COMMAND) & SUDOERS)
async def setvar_heroku(client, message):
    await message.reply_text(_NOT_HEROKU)


@app.on_message(filters.command(DELVAR_COMMAND) & SUDOERS)
async def delvar_heroku(client, message):
    await message.reply_text(_NOT_HEROKU)


@app.on_message(filters.command(GETVAR_COMMAND) & SUDOERS)
async def getvar_heroku(client, message):
    await message.reply_text(_NOT_HEROKU)


@app.on_message(filters.command(RESTART_COMMAND) & SUDOERS)
async def restart_heroku(client, message):
    await message.reply_text(_NOT_HEROKU)
