import discord
from discord.ext import commands
import json
import os
import random

# === التوكن (ضعه لاحقًا في Railway كـ متغير سري) ===
TOKEN = os.getenv("DISCORD_TOKEN")

# === إعدادات البوت ===
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='-', intents=intents)

# === تحميل أو إنشاء ملف المستخدمين ===
if os.path.exists('users.json'):
    with open('users.json', 'r') as f:
        users = json.load(f)
else:
    users = {}

def save_users():
    with open('users.json', 'w') as f:
        json.dump(users, f, indent=4)

# === دالة لضمان وجود المستخدم ===
def ensure_user(user_id):
    if user_id not in users:
        users[user_id] = {
            "balance": 1000,
            "inventory": {
                "knife": 0,
                "mk2": 0,
                "car_key": 0,
                "house_key": 0
            }
        }
        save_users()

# === الأمر: money ===
@bot.command(name='money')
async def money(ctx):
    user_id = str(ctx.author.id)
    ensure_user(user_id)
    bal = users[user_id]["balance"]
    await ctx.send(f"💰 Your balance: ${bal:,}")

# === الأمر: shop ===
@bot.command(name='shop')
async def shop(ctx):
    embed = discord.Embed(title="🏪 Shop - Choose an item:", color=0x00ff00)
    embed.add_field(name="1. Knife", value="$200", inline=False)
    embed.add_field(name="2. MK2 Rifle", value="$200,000", inline=False)
    embed.add_field(name="3. Car Key (Mustang)", value="$150,000", inline=False)
    embed.add_field(name="4. House Key (South)", value="$200,000", inline=False)
    embed.set_footer(text="Use: -buy <item> | Example: -buy knife")
    await ctx.send(embed=embed)

# === الأمر: buy ===
@bot.command(name='buy')
async def buy(ctx, item: str):
    user_id = str(ctx.author.id)
    ensure_user(user_id)
    item = item.lower()
    prices = {
        "knife": 200,
        "mk2": 200000,
        "car_key": 150000,
        "house_key": 200000
    }
    if item not in prices:
        await ctx.send("❌ Invalid item. Use: knife, mk2, car_key, house_key")
        return

    price = prices[item]
    if users[user_id]["balance"] < price:
        await ctx.send("❌ You don't have enough money!")
        return

    users[user_id]["balance"] -= price
    users[user_id]["inventory"][item] += 1
    save_users()
    await ctx.send(f"✅ You bought a {item.replace('_', ' ')} for ${price:,}!")

# === الأمر: rob ===
@bot.command(name='rob')
async def rob(ctx, target: str):
    user_id = str(ctx.author.id)
    ensure_user(user_id)
    target = target.lower()
    inventory = users[user_id]["inventory"]

    if target == "shop":
        if inventory["knife"] < 1:
            await ctx.send("❌ You need a knife to rob the shop! Buy one with `-buy knife`.")
            return
        amount = 5000
        users[user_id]["balance"] += amount
        await ctx.send(f"✅ You robbed the shop! +${amount}")

    elif target == "bank":
        if inventory["mk2"] < 1:
            await ctx.send("❌ You need an MK2 rifle to rob the bank!")
            return
        amount = 100000
        users[user_id]["balance"] += amount
        await ctx.send(f"✅ You robbed the bank! +${amount:,}")

    elif target == "construction":
        if inventory["mk2"] < 1:
            await ctx.send("❌ You need an MK2 rifle to rob the construction site!")
            return
        amount = 40000
        users[user_id]["balance"] += amount
        await ctx.send(f"✅ You robbed the construction site! +${amount:,}")

    else:
        await ctx.send("❌ Invalid target. Use: `shop`, `bank`, or `construction`")

    save_users()

# === تشغيل البوت ===
@bot.event
async def on_ready():
    print(f"✅ {bot.user} is online and ready!")

# === الحماية من الأخطاء ===
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return  # تجاهل أوامر غير معروفة
    raise error

# === التشغيل ===
bot.run(TOKEN)
