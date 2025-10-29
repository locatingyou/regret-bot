import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN", "MTQyOTQwNDMzNjc0Nzk3NDY4Nw.GNAZAW.4VEWW7qtK05cd-YWZni20hEPn7HytNtaUrKnmE")
PREFIX = os.getenv("BOT_PREFIX", ",")
OWNER_IDS = [1423011606782021763]

COLOR = 0xa6afe7
APPROVE_EMOJI = "<:approve:1431624157916958795>"
DENY_EMOJI = "<:deny:1431626916036739072>"

STATUS_MESSAGES = [
    "✨ regret.best",
    "✨ regret.best/support", 
    "✨ regret.best/commands",
]

LAVALINK_NODES = [
    {
        "uri": "https://lava-v4.ajieblogs.eu.org:443",
        "password": "https://dsc.gg/ajidevserver"
    },
    {
        "uri": "https://lavalinkv4.serenetia.com:443", 
        "password": "https://dsc.gg/ajidevserver"
    }
]

HELP_INVITE_URL = "https://discord.com/api/oauth2/authorize?client_id=1429404336747974687&permissions=8&scope=bot"
COG_EMOJIS = {
    "Information": "<:guide:1429426928766418954>",
    "Moderation": "<:certifiedmodlight:1429456818081628280>",
    "Utility": "<:moderationn:1429455420136882268>",
    "Fun": "🎮",
    "Music": "🎵",
    "LastFM": "<:lastfm:1429455027621199915>",
    "Economy": "💰",
    "Leveling": "⭐",
    "Admin": "<:discordstuff:1429426935288827905>",
    "VoiceMaster": "🎤",
    "Configuration": "⚙️"
}
