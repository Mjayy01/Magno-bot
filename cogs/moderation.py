import discord
from discord import app_commands
from discord.ext import commands
from datetime import timedelta

async def log_action(bot: commands.Bot, guild: discord.Guild, embed: discord.Embed):
channel = guild.get_channel(getattr(bot, “modlog_channel_id”, 0))
if channel:
await channel.send(embed=embed)

class Moderation(commands.Cog):
def **init**(self, bot: commands.Bot):
self.bot = bot

```
@app_commands.command(name="kick", description="Kick a member from the server")
@app_commands.describe(member="Member to kick", reason="Reason for the kick")
@app_commands.checks.has_permissions(kick_members=True)
async def kick(self, interaction: discord.Interaction, member: discord.Member, reason: str = "No reason provided"):
    await member.kick(reason=reason)
    embed = discord.Embed(title="👢 Member Kicked", color=discord.Color.orange())
    embed.add_field(name="User", value=f"{member} ({member.id})", inline=False)
    embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
    embed.add_field(name="Reason", value=reason, inline=False)
    await interaction.response.send_message(embed=embed)
    await log_action(self.bot, interaction.guild, embed)

@app_commands.command(name="ban", description="Ban a member from the server")
@app_commands.describe(member="Member to ban", reason="Reason for the ban")
@app_commands.checks.has_permissions(ban_members=True)
async def ban(self, interaction: discord.Interaction, member: discord.Member, reason: str = "No reason provided"):
    await member.ban(reason=reason)
    embed = discord.Embed(title="🔨 Member Banned", color=discord.Color.red())
    embed.add_field(name="User", value=f"{member} ({member.id})", inline=False)
    embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
    embed.add_field(name="Reason", value=reason, inline=False)
    await interaction.response.send_message(embed=embed)
    await log_action(self.bot, interaction.guild, embed)

@app_commands.command(name="timeout", description="Timeout (mute) a member for a duration in minutes")
@app_commands.describe(member="Member to timeout", minutes="Duration in minutes", reason="Reason")
@app_commands.checks.has_permissions(moderate_members=True)
async def timeout(self, interaction: discord.Interaction, member: discord.Member, minutes: int, reason: str = "No reason provided"):
    duration = timedelta(minutes=minutes)
    await member.timeout(duration, reason=reason)
    embed = discord.Embed(title="🔇 Member Timed Out", color=discord.Color.gold())
    embed.add_field(name="User", value=f"{member} ({member.id})", inline=False)
    embed.add_field(name="Duration", value=f"{minutes} minute(s)", inline=False)
    embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
    embed.add_field(name="Reason", value=reason, inline=False)
    await interaction.response.send_message(embed=embed)
    await log_action(self.bot, interaction.guild, embed)

@app_commands.command(name="clear", description="Bulk delete messages in this channel")
@app_commands.describe(amount="Number of messages to delete (max 100)")
@app_commands.checks.has_permissions(manage_messages=True)
async def clear(self, interaction: discord.Interaction, amount: int):
    amount = min(amount, 100)
    await interaction.response.defer(ephemeral=True)
    deleted = await interaction.channel.purge(limit=amount)
    await interaction.followup.send(f"🧹 Deleted {len(deleted)} message(s).", ephemeral=True)

@kick.error
@ban.error
@timeout.error
@clear.error
async def perm_error(self, interaction: discord.Interaction, error):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("You don't have permission to do that.", ephemeral=True)
    else:
        await interaction.response.send_message(f"Error: {error}", ephemeral=True)
```

async def setup(bot: commands.Bot):
await bot.add_cog(Moderation(bot))
