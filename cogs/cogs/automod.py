import re
import time
import discord
from discord.ext import commands

INVITE_RE = re.compile(r”(discord.gg/|discordapp.com/invite/|discord.com/invite/)”, re.IGNORECASE)
SPAM_WINDOW_SECONDS = 6
SPAM_MSG_THRESHOLD = 5

class AutoMod(commands.Cog):
def **init**(self, bot: commands.Bot):
self.bot = bot
self.message_log = {}  # user_id -> list[timestamps]

```
@commands.Cog.listener()
async def on_message(self, message: discord.Message):
    if message.author.bot or not message.guild:
        return

    # Invite link filter (allow admins/mods to bypass)
    if INVITE_RE.search(message.content) and not message.author.guild_permissions.manage_messages:
        await message.delete()
        warn_msg = await message.channel.send(
            f"{message.author.mention} invite links aren't allowed here.", delete_after=5
        )
        await self._log(message.guild, message.author, "Posted an invite link (auto-deleted)")
        return

    # Basic spam detection: N messages within window
    now = time.time()
    history = self.message_log.setdefault(message.author.id, [])
    history.append(now)
    self.message_log[message.author.id] = [t for t in history if now - t < SPAM_WINDOW_SECONDS]

    if len(self.message_log[message.author.id]) >= SPAM_MSG_THRESHOLD:
        try:
            await message.author.timeout(discord.utils.utcnow() + __import__("datetime").timedelta(minutes=5),
                                          reason="Auto-mod: spam detected")
            await message.channel.send(
                f"{message.author.mention} has been timed out for spamming.", delete_after=8
            )
            await self._log(message.guild, message.author, "Auto-timeout: message spam (5 msgs / 6s)")
        except discord.Forbidden:
            pass
        self.message_log[message.author.id] = []

async def _log(self, guild: discord.Guild, member: discord.Member, reason: str):
    channel = guild.get_channel(getattr(self.bot, "modlog_channel_id", 0))
    if channel:
        embed = discord.Embed(title="🛡️ Auto-Mod Action", color=discord.Color.dark_orange())
        embed.add_field(name="User", value=f"{member} ({member.id})", inline=False)
        embed.add_field(name="Action", value=reason, inline=False)
        await channel.send(embed=embed)
```

async def setup(bot: commands.Bot):
await bot.add_cog(AutoMod(bot))
