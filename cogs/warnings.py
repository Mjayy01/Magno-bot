import discord
import json
import os
from discord import app_commands
from discord.ext import commands

DATA_FILE = “warnings.json”

def load_warnings():
if os.path.exists(DATA_FILE):
with open(DATA_FILE, “r”) as f:
return json.load(f)
return {}

def save_warnings(data):
with open(DATA_FILE, “w”) as f:
json.dump(data, f, indent=2)

class Warnings(commands.Cog):
def **init**(self, bot: commands.Bot):
self.bot = bot
self.data = load_warnings()

```
@app_commands.command(name="warn", description="Issue a warning to a member")
@app_commands.describe(member="Member to warn", reason="Reason for the warning")
@app_commands.checks.has_permissions(moderate_members=True)
async def warn(self, interaction: discord.Interaction, member: discord.Member, reason: str):
    guild_id = str(interaction.guild.id)
    user_id = str(member.id)
    self.data.setdefault(guild_id, {}).setdefault(user_id, [])
    self.data[guild_id][user_id].append({
        "reason": reason,
        "moderator": str(interaction.user.id),
    })
    save_warnings(self.data)

    count = len(self.data[guild_id][user_id])
    embed = discord.Embed(title="⚠️ Warning Issued", color=discord.Color.yellow())
    embed.add_field(name="User", value=f"{member} ({member.id})", inline=False)
    embed.add_field(name="Reason", value=reason, inline=False)
    embed.add_field(name="Total Warnings", value=str(count), inline=False)
    await interaction.response.send_message(embed=embed)

    modlog = interaction.guild.get_channel(getattr(self.bot, "modlog_channel_id", 0))
    if modlog:
        await modlog.send(embed=embed)

@app_commands.command(name="warnings", description="View a member's warning history")
@app_commands.describe(member="Member to check")
async def warnings_cmd(self, interaction: discord.Interaction, member: discord.Member):
    guild_id = str(interaction.guild.id)
    user_id = str(member.id)
    user_warnings = self.data.get(guild_id, {}).get(user_id, [])

    if not user_warnings:
        await interaction.response.send_message(f"{member.mention} has no warnings.", ephemeral=True)
        return

    embed = discord.Embed(title=f"Warnings for {member}", color=discord.Color.yellow())
    for i, w in enumerate(user_warnings, 1):
        mod = interaction.guild.get_member(int(w["moderator"]))
        mod_name = mod.mention if mod else "Unknown"
        embed.add_field(name=f"#{i}", value=f"Reason: {w['reason']}\nBy: {mod_name}", inline=False)
    await interaction.response.send_message(embed=embed, ephemeral=True)

@app_commands.command(name="clearwarnings", description="Clear all warnings for a member")
@app_commands.describe(member="Member to clear")
@app_commands.checks.has_permissions(moderate_members=True)
async def clearwarnings(self, interaction: discord.Interaction, member: discord.Member):
    guild_id = str(interaction.guild.id)
    user_id = str(member.id)
    self.data.setdefault(guild_id, {})[user_id] = []
    save_warnings(self.data)
    await interaction.response.send_message(f"Cleared all warnings for {member.mention}.", ephemeral=True)
```

async def setup(bot: commands.Bot):
await bot.add_cog(Warnings(bot))
