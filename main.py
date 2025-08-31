import discord
from discord.ext import commands
from discord import app_commands
import os

from myserver import server_on

intents = discord.Intents.default()
intents.guilds = True
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


# Dictionary เก็บ config per guild
guild_configs = {}

# ----------------- /setup command -----------------
@bot.tree.command(name="setup", description="Setup bot with role and channel")
async def setup(interaction: discord.Interaction):
    guild = interaction.guild
    if not guild:
        await interaction.response.send_message("This command can only be used in a server.", ephemeral=True)
        return

    # สร้างเมนูเลือก Role
    role_options = [
        discord.SelectOption(label=role.name, value=str(role.id))
        for role in guild.roles if not role.is_default()
    ]

    # สร้างเมนูเลือก Channel
    channel_options = [
        discord.SelectOption(label=channel.name, value=str(channel.id))
        for channel in guild.text_channels
    ]

    # Select Menu สำหรับ Role
    class RoleSelect(discord.ui.Select):
        def __init__(self):
            super().__init__(placeholder="เลือก Role ที่จะให้ bot ใช้งาน", min_values=1, max_values=1, options=role_options)

        async def callback(self, interaction: discord.Interaction):
            selected_role_id = int(self.values[0])
            if guild.id not in guild_configs:
                guild_configs[guild.id] = {}
            guild_configs[guild.id]["role_id"] = selected_role_id
            await interaction.response.send_message(f"เลือก Role: <@&{selected_role_id}> เรียบร้อย!", ephemeral=True)

    # Select Menu สำหรับ Channel
    class ChannelSelect(discord.ui.Select):
        def __init__(self):
            super().__init__(placeholder="เลือก Channel ที่ bot จะทำงาน", min_values=1, max_values=1, options=channel_options)

        async def callback(self, interaction: discord.Interaction):
            selected_channel_id = int(self.values[0])
            if guild.id not in guild_configs:
                guild_configs[guild.id] = {}
            guild_configs[guild.id]["channel_id"] = selected_channel_id
            await interaction.response.send_message(f"เลือก Channel: <#{selected_channel_id}> เรียบร้อย!", ephemeral=True)

    view = discord.ui.View()
    view.add_item(RoleSelect())
    view.add_item(ChannelSelect())

    await interaction.response.send_message("กรุณาเลือก Role และ Channel สำหรับ Bot:", view=view, ephemeral=True)

# ----------------- !vry command -----------------
@bot.command()
async def vry(ctx):
    guild_id = ctx.guild.id
    if guild_id not in guild_configs:
        await ctx.send("ยังไม่ได้ตั้งค่า Role และ Channel โปรดใช้ /setup ก่อน")
        return

    config = guild_configs[guild_id]

    # ตรวจสอบว่า user พิมพ์ใน Channel ที่ตั้งค่าไว้
    if "channel_id" in config and ctx.channel.id != config["channel_id"]:
        await ctx.send(f"คำสั่งนี้ใช้ได้เฉพาะในช่อง <#{config['channel_id']}> เท่านั้น")
        return

    role_id = config.get("role_id")
    if not role_id:
        await ctx.send("ยังไม่ได้ตั้งค่า Role โปรดใช้ /setup ก่อน")
        return

    role = ctx.guild.get_role(role_id)
    if not role:
        await ctx.send("Role ที่ตั้งค่าไว้ไม่ถูกต้อง")
        return

    # เพิ่ม Role ให้ผู้ใช้
    try:
        await ctx.author.add_roles(role)
        await ctx.send(f"✅ ให้ Role {role.mention} เรียบร้อยแล้ว!")
    except discord.Forbidden:
        await ctx.send("❌ บอทไม่มีสิทธิ์ในการมอบ Role นี้")
    except Exception as e:
        await ctx.send(f"เกิดข้อผิดพลาด: {e}")

# ----------------- /help command -----------------
@bot.tree.command(name="help", description="ดูวิธีใช้งานบอท")
async def help(interaction: discord.Interaction):
    embed = discord.Embed(
        title="📌 วิธีใช้งานบอท",
        description="คำสั่งและวิธีใช้ทั้งหมดของบอท",
        color=discord.Color.blue()
    )

    embed.add_field(
        name="!vry",
        value="พิมพ์ !vry\n"
              "1️⃣ bot จะให้ Role ที่ /setup เอาไว้\n"
              "2️⃣ bot จะทำงานใน Channel /setup เอาไว้ ",
        inline=False
    )

    embed.add_field(
        name="!vry",
        value="ใช้มอบ Role ให้กับผู้ใช้\n"
              "✅ สามารถใช้ได้เฉพาะ Channel ที่ตั้งค่าใน /setup เท่านั้น",
        inline=False
    )

    embed.set_footer(text="Bot โดย Ratikro | ใช้งานง่าย ปลอดภัย")
    
    await interaction.response.send_message(embed=embed, ephemeral=True)

# ----------------- ตัวอย่างการใช้งาน Bot ใน Channel -----------------
@bot.event
async def on_message(message):
    if message.author.bot:
        return

    guild_id = message.guild.id
    if guild_id in guild_configs:
        config = guild_configs[guild_id]
        if "channel_id" in config and message.channel.id == config["channel_id"]:
            await message.channel.send(f"สวัสดี {message.author.mention}! ")

    await bot.process_commands(message)

# ----------------- on_ready -----------------
@bot.event
async def on_ready():
    # ตั้งสถานะเป็น "Streaming"
    streaming = discord.Streaming(
        name="พร้อมใช้งาน💜",          # ชื่อที่จะแสดง
        url="https://www.youtube.com/" # ลิงก์ไปยัง Twitch
    )
    await bot.change_presence(activity=streaming)
    print(f"✅ บอทออนไลน์แล้ว: {bot.user}")

server_on()

bot.run(os.getenv('TOKEN'))