# -*- encoding: utf-8 -*-

import os
import secrets
from datetime import datetime

from dotenv import load_dotenv


load_dotenv()


def get_config():
    return {
        # No hard-coded fallback: use SECRET_KEY from the environment/.env,
        # otherwise generate a random key for this process (local use only).
        "SECRET_KEY": os.getenv("SECRET_KEY") or secrets.token_hex(32),
        "MYSQL_HOST": os.getenv("MYSQL_HOST", "127.0.0.1"),
        "MYSQL_PORT": int(os.getenv("MYSQL_PORT", "3306")),
        "MYSQL_USER": os.getenv("MYSQL_USER", ""),
        "MYSQL_PASSWORD": os.getenv("MYSQL_PASSWORD", ""),
        "MYSQL_DATABASE": os.getenv("MYSQL_DATABASE", "gym_booking"),
        "NOW": datetime.now,
    }
