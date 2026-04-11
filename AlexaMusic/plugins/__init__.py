# Copyright (C) 2025 by Alexa_Help @ Github, < https://github.com/TheTeamAlexa >
# Subscribe On YT < Jankari Ki Duniya >. All rights reserved. © Alexa © Yukki.

"""
TheTeamAlexa is a project of Telegram bots with variety of purposes.
Copyright (c) 2021 ~ Present Team Alexa <https://github.com/TheTeamAlexa>

This program is free software: you can redistribute it and can modify
as you want or you can collabe if you have new ideas.
"""

import os
from pathlib import Path


def __list_all_modules():
    work_dir = Path(__file__).parent
    mod_paths = work_dir.glob("*/*.py")

    return [
        "." + str(p.relative_to(work_dir)).replace(os.sep, ".")[:-3]
        for p in mod_paths
        if p.is_file() and not p.name.startswith("__")
    ]


ALL_MODULES = sorted(__list_all_modules())
__all__ = ALL_MODULES + ["ALL_MODULES"]
