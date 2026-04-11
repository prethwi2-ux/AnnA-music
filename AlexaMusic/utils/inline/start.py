# Copyright (C) 2025 by Alexa_Help @ Github, < https://github.com/TheTeamAlexa >

"""
TheTeamAlexa is a project of Telegram bots with variety of purposes.
Copyright (c) 2021 ~ Present Team Alexa <https://github.com/TheTeamAlexa>

This program is free software: you can redistribute it and can modify
as you want or you can collabe if you have new ideas.
"""

from typing import Union

import config  # Use module-level access so owner's runtime overrides take effect
from pyrogram.types import InlineKeyboardButton

from AlexaMusic import app


def start_pannel(_):
    buttons = [
        [
            InlineKeyboardButton(
                text=_["S_B_1"],
                url=f"https://t.me/{app.username}?start=help",
            ),
            InlineKeyboardButton(text=_["S_B_2"], callback_data="settings_helper"),
        ],
    ]
    if config.SUPPORT_CHANNEL and config.SUPPORT_GROUP:
        buttons.append(
            [
                InlineKeyboardButton(text=_["S_B_4"], url=f"{config.SUPPORT_CHANNEL}"),
                InlineKeyboardButton(text=_["S_B_3"], url=f"{config.SUPPORT_GROUP}"),
            ]
        )
    else:
        if config.SUPPORT_CHANNEL:
            buttons.append(
                [InlineKeyboardButton(text=_["S_B_4"], url=f"{config.SUPPORT_CHANNEL}")]
            )
        if config.SUPPORT_GROUP:
            buttons.append(
                [InlineKeyboardButton(text=_["S_B_3"], url=f"{config.SUPPORT_GROUP}")]
            )
    return buttons


def private_panel(_, BOT_USERNAME, OWNER: Union[bool, int] = None, is_owner: bool = False):
    """
    Build the private chat start panel.
    is_owner=True adds an exclusive "⚙️ Manage Links" button for the bot owner.
    """
    buttons = [
        [InlineKeyboardButton(text=_["S_B_8"], callback_data="settings_back_helper")]
    ]
    if config.SUPPORT_CHANNEL and config.SUPPORT_GROUP:
        buttons.append(
            [
                InlineKeyboardButton(text=_["S_B_4"], url=f"{config.SUPPORT_CHANNEL}"),
                InlineKeyboardButton(text=_["S_B_3"], url=f"{config.SUPPORT_GROUP}"),
            ]
        )
    else:
        if config.SUPPORT_CHANNEL:
            buttons.append(
                [InlineKeyboardButton(text=_["S_B_4"], url=f"{config.SUPPORT_CHANNEL}")]
            )
        if config.SUPPORT_GROUP:
            buttons.append(
                [InlineKeyboardButton(text=_["S_B_3"], url=f"{config.SUPPORT_GROUP}")]
            )
    buttons.append(
        [
            InlineKeyboardButton(
                text=_["S_B_5"],
                url=f"https://t.me/{BOT_USERNAME}?startgroup=true",
            )
        ]
    )
    if config.GITHUB_REPO and config.OWNER_ID:
        buttons.append(
            [
                InlineKeyboardButton(
                    text=_["S_B_7"], url=f"tg://user?id={config.OWNER_ID}"
                ),
                InlineKeyboardButton(text=_["S_B_6"], url=f"{config.GITHUB_REPO}"),
            ]
        )
    else:
        if config.GITHUB_REPO:
            buttons.append(
                [
                    InlineKeyboardButton(text=_["S_B_6"], url=f"{config.GITHUB_REPO}"),
                ]
            )
        if OWNER:
            buttons.append(
                [
                    InlineKeyboardButton(
                        text=_["S_B_7"], url=f"tg://user?id={config.OWNER_ID}"
                    ),
                ]
            )

    # ── Owner-exclusive panel button ──────────────────────────────────────────
    if is_owner:
        buttons.append(
            [
                InlineKeyboardButton(
                    text="⚙️ Manage Bot Links",
                    callback_data="ownerlinks_panel",
                )
            ]
        )

    return buttons
