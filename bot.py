import discord
from discord.ext import commands
import aiohttp
from io import BytesIO
import mimetypes

# 你的 Discord Bot 令牌
DISCORD_TOKEN = ""

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.command()
async def sync(message):
    await bot.tree.sync()
    await message.reply('✅ Synced')

@sync.error
async def sync_error(message, error):
    if isinstance(error, commands.CheckFailure):
        await message.reply('🚫 Failed')

@bot.hybrid_command()
async def image(message):
    """随机获取一张二次元图片"""
    try:
        # 检查是否是交互式上下文
        if hasattr(message, 'interaction') and message.interaction:
            # 延迟响应，避免交互超时
            await message.defer()
        
        async with aiohttp.ClientSession() as session:
            async with session.get("https://api.hypermoe.com/image?mode=random") as response:
                if response.status == 200:
                    # 读取图片数据
                    image_data = await response.read()
                    
                    # 根据Content-Type确定文件扩展名
                    content_type = response.headers.get('Content-Type', 'image/jpeg')
                    extension = mimetypes.guess_extension(content_type) or '.jpg'
                    
                    # 创建discord文件对象
                    image_file = discord.File(BytesIO(image_data), filename=f"image{extension}")
                    
                    # 创建嵌入消息，引用附件中的图片
                    embed = discord.Embed(
                        title="这是你的二次元图片",
                        color=discord.Color.random()
                    )
                    embed.set_image(url="attachment://image" + extension)
                    
                    # 根据上下文类型选择发送方式
                    if hasattr(message, 'followup'):
                        await message.followup.send(embed=embed, file=image_file)
                    else:
                        await message.send(embed=embed, file=image_file)
                else:
                    if hasattr(message, 'followup'):
                        await message.followup.send("❌ 获取图片失败")
                    else:
                        await message.send("❌ 获取图片失败")
    except Exception as e:
        if hasattr(message, 'followup'):
            await message.followup.send(f"❌ 发生错误: {str(e)}")
        else:
            await message.send(f"❌ 发生错误: {str(e)}")

bot.run(DISCORD_TOKEN)