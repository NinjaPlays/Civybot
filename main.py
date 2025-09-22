import discord
from discord.ext import commands
import json
import random
import time
import os

# --- CONFIG ---
BOT_PREFIX = "!"
DATA_FILE = "players.json"
ANNOUNCE_CHANNEL_ID = 123456789012345678  # <-- replace with your channel ID

# --- Bot Setup ---
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix=BOT_PREFIX, intents=intents)

# --- Data Handling ---
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}

def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump(players, f, indent=4)

players = load_data()

def ensure_player(user_id):
    if user_id not in players:
        players[user_id] = {
            "gold": 0,
            "resources": {"wood": 0, "stone": 0, "iron": 0},
            "last_quickmine": 0,
            "last_bigmine": 0,
            "last_daily": 0
        }

# --- Commands ---

@bot.event
async def on_ready():
    print(f"✅ {bot.user} is online and ready!")

@bot.command()
async def resources(ctx):
    """Check your gold and resources"""
    user_id = str(ctx.author.id)
    ensure_player(user_id)

    data = players[user_id]
    res = data["resources"]
    await ctx.send(
        f"💰 **{ctx.author.display_name}'s Resources**\n"
        f"Gold: {data['gold']}\n"
        f"Wood: {res['wood']} | Stone: {res['stone']} | Iron: {res['iron']}"
    )

@bot.command()
async def quickmine(ctx, resource: str):
    """Mine a small amount (30s cooldown)"""
    user_id = str(ctx.author.id)
    ensure_player(user_id)

    now = time.time()
    last = players[user_id]["last_quickmine"]

    if now - last < 30:
        remaining = int(30 - (now - last))
        await ctx.send(f"⏳ Slow down {ctx.author.mention}, you can quick mine again in {remaining}s.")
        return

    if resource not in ["wood", "stone", "iron"]:
        await ctx.send("⚒️ Invalid resource! Choose wood, stone, or iron.")
        return

    gained = random.randint(8, 15)
    players[user_id]["resources"][resource] += gained
    players[user_id]["last_quickmine"] = now
    save_data()

    await ctx.send(f"⚒️ {ctx.author.mention} quick mined and got **{gained} {resource}**!")

@bot.command()
async def bigmine(ctx, resource: str):
    """Mine a big amount (1/day)"""
    user_id = str(ctx.author.id)
    ensure_player(user_id)

    now = time.time()
    last = players[user_id]["last_bigmine"]

    if now - last < 86400:  # 24 hours
        remaining = 86400 - (now - last)
        hours = int(remaining // 3600)
        minutes = int((remaining % 3600) // 60)
        await ctx.send(f"⏳ You already used your big mine! Try again in {hours}h {minutes}m.")
        return

    if resource not in ["wood", "stone", "iron"]:
        await ctx.send("⚒️ Invalid resource! Choose wood, stone, or iron.")
        return

    gained = random.randint(90, 120)
    players[user_id]["resources"][resource] += gained
    players[user_id]["last_bigmine"] = now
    save_data()

    await ctx.send(f"💥 {ctx.author.mention} used **big mine** and got **{gained} {resource}**!")

@bot.command()
async def daily(ctx):
    """Claim daily resources (1/day, announces to everyone)"""
    user_id = str(ctx.author.id)
    ensure_player(user_id)

    now = time.time()
    last = players[user_id]["last_daily"]

    if now - last < 86400:  # 24 hours
        remaining = 86400 - (now - last)
        hours = int(remaining // 3600)
        minutes = int((remaining % 3600) // 60)
        await ctx.send(f"⏳ You’ve already claimed your daily reward! Try again in {hours}h {minutes}m.")
        return

    # Give daily resources
    players[user_id]["resources"]["wood"] += random.randint(80, 120)
    players[user_id]["resources"]["stone"] += random.randint(80, 120)
    players[user_id]["resources"]["iron"] += random.randint(80, 120)
    players[user_id]["last_daily"] = now
    save_data()

    # Tell the player
    await ctx.send(f"🎁 {ctx.author.mention}, you received your **daily resources**! Check with `!resources` 💰")

    # Announce to everyone
    channel = bot.get_channel(ANNOUNCE_CHANNEL_ID)
    if channel:
        await channel.send(f"@everyone 🌍 {ctx.author.display_name} just claimed their **daily resources**!")

# --- Run the Bot ---
bot.run(os.getenv("BOT_TOKEN"))  # Add your token in Replit Secrets
