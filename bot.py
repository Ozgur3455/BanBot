import discord
from discord.ext import commands
from config import token  # Botun tokenini config dosyasından içe aktarma

intents = discord.Intents.default()
intents.members = True  # Botun kullanıcılarla çalışmasına ve onları banlamasına izin verir
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)
@bot.event
async def on_member_join(member):
    # Karşılama mesajı gönderme
    for channel in member.guild.text_channels:
        await channel.send({member.mention})
@bot.event
async def on_ready():
    print(f'Giriş yapıldı:  {bot.user.name}')
@bot.event
@commands.has_permissions(ban_members=True)
@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    if "https://" in message.content:
        try:
            await message.delete() # Önce kanıtı temizle
            await message.author.ban(reason="Otomatik link koruması")
            await message.channel.send(f"⚠️ {message.author.name} link paylaştığı için uçuruldu!")
        except discord.Forbidden:
            await message.channel.send("❌ Bu kullanıcıyı banlamaya yetkim yetmiyor! (Rolüm daha aşağıda olabilir)")
        except Exception as e:
            print(f"Hata: {e}")

    # Komutların çalışması için bunu unutma!
    await bot.process_commands(message)
    
@bot.command()
async def start(ctx):
    await ctx.send("Merhaba! Ben bir sohbet yöneticisi botuyum!")

@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member = None):
    if member:
        if ctx.author.top_role <= member.top_role:
            await ctx.send("Eşit veya daha yüksek rütbeli bir kullanıcıyı banlamak mümkün değildir!")
        else:
            await ctx.guild.ban(member)
            await ctx.send(f"Kullanızı {member.name} banlandı")
    else:
        await ctx.send("Bu komut banlamak istediğiniz kullanıcıyı işaret etmelidir. Örneğin: `!ban @user`")

@ban.error
async def ban_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("Bu komutu çalıştırmak için yeterli izniniz yok.")
    elif isinstance(error, commands.MemberNotFound):
        await ctx.send("Kullanıcı bulunamadı!")

bot.run(token)