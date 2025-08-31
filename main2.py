import discord
from discord.ext import commands
from discord import app_commands
import os

from myserver import server_on

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)


# เก็บ whitelist user id
whitelist = set()

@bot.event
async def on_ready():
    # ตั้งสถานะเป็น "Streaming"
    streaming = discord.Streaming(
        name="พร้อมใช้งาน💜",          # ชื่อที่จะแสดง
        url="https://www.youtube.com/" # ลิงก์ไปยัง Twitch
    )
    await bot.change_presence(activity=streaming)
    print(f"✅ บอทออนไลน์แล้ว: {bot.user}")

# ✅ ตรวจจับข้อความ
@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:  # ไม่ตรวจบอท
        return

    # ถ้าพบ https:// และ user ไม่อยู่ใน whitelist
    if "https://" in message.content and message.author.id not in whitelist:
        try:
            # ส่ง DM แจ้งก่อนโดนแบน
            await message.author.send(
                "⚠️ คุณถูกแบนจากเซิร์ฟเวอร์ เพราะส่งลิงก์ (https://) โดยไม่ได้รับอนุญาต"
            )
            # แบน user
            await message.guild.ban(
                message.author,
                reason="ส่งลิงก์โดยไม่ได้รับอนุญาต"
            )
            # แจ้งในห้อง
            await message.channel.send(
                f"🚫 ผู้ใช้ {message.author.mention} ถูกแบนเพราะส่งลิงก์โดยไม่ได้ whitelist"
            )
        except Exception as e:
            print(f"ไม่สามารถแบน {message.author}: {e}")

    # อนุญาตให้ command อื่นๆ ทำงานได้
    await bot.process_commands(message)

# ✅ คำสั่ง /whitelist <user>
@bot.tree.command(name="whitelist", description="เพิ่ม user เข้า whitelist (อนุญาตส่งลิงก์ได้)")
@app_commands.describe(user="เลือกผู้ใช้ที่จะอนุญาตส่งลิงก์")
@app_commands.checks.has_permissions(administrator=True)
async def whitelist_cmd(interaction: discord.Interaction, user: discord.Member):
    whitelist.add(user.id)
    await interaction.response.send_message(
        f"✅ {user.mention} ถูกเพิ่มเข้า whitelist แล้ว สามารถส่งลิงก์ได้",
        ephemeral=True
    )

# ✅ Error handler สำหรับ /whitelist (ถ้าไม่มีสิทธิ์)
@whitelist_cmd.error
async def whitelist_error(interaction: discord.Interaction, error):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message(
            "❌ คุณไม่มีสิทธิ์ใช้คำสั่งนี้",
            ephemeral=True
        )

server_on()

bot.run(os.getenv('TOKEN'))