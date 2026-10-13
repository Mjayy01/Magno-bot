import os
import asyncio
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
WELCOME_CHANNEL_ID = int(os.getenv("WELCOME_CHANNEL_ID", "0"))
MODLOG_CHANNEL_ID = int(os.getenv("MODLOG_CHANNEL_ID", "0"))
WELCOME_BANNER_URL = os.getenv("WELCOME_BANNER_URL", "")

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)
bot.modlog_channel_id = MODLOG_CHANNEL_ID


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash command(s)")
    except Exception as e:
        print(f"Slash sync failed: {e}")


@bot.event
async def on_member_join(member: discord.Member):
    channel = member.guild.get_channel(WELCOME_CHANNEL_ID)
    if channel is None:
        return

    embed = discord.Embed(
        title=f"Welcome to {member.guild.name}! 🎉",
        description=(
            f"Hey {member.mention}, glad you're here!\n\n"
            f"📌 Check the rules channel to get started.\n"
            f"💬 Introduce yourself and say hi to the community."
        ),
        color=discord.Color.blurple(),
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    if WELCOME_BANNER_URL:
        embed.set_image(url=WELCOME_BANNER_URL)
    embed.set_footer(text=f"Member #{member.guild.member_count}")

    await channel.send(embed=embed)


async def load_extensions():
    await bot.load_extension("cogs.moderation")
    await bot.load_extension("cogs.automod")
    await bot.load_extension("cogs.warnings")


async def main():
    async with bot:
        await load_extensions()
        await bot.start(TOKEN)


if __name__ == "__main__":
    asyncio.run(main())
