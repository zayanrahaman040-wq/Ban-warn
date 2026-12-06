import discord
from discord.ext import commands
import aiohttp
import os

# --- CONFIG RAILWAY ---
TOKEN = os.getenv("DISCORD_TOKEN")
FORUM_CHANNEL_ID = 1578887382617563230
GUILD_ID = 1577793166525079592

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# --- FUNZIONE PER PRENDERE FACCIA ROBLOX ---
async def get_roblox_data(username):
    async with aiohttp.ClientSession() as session:
        async with session.post("https://users.roblox.com/v1/usernames/users", json={"usernames": [username], "excludeBannedUsers": False}) as r:
            data = await r.json()
            if not data.get("data"):
                return None, None
            user_id = data["data"][0]["id"]
        
        async with session.get(f"https://thumbnails.roblox.com/v1/users/avatar-headshot?userIds={user_id}&size=420x420&format=Png&isCircular=false") as r2:
            data2 = await r2.json()
            avatar = data2["data"][0]["imageUrl"]
            return user_id, avatar
    return None, None

# --- MODAL BAN ---
class BanModal(discord.ui.Modal, title="BAN - Cittadino"):
    nome = discord.ui.TextInput(label="Nome Roblox", placeholder="Es. Gigitopo17", required=True)
    motivo = discord.ui.TextInput(label="MOTIVO", placeholder="Es. Raid", required=True)
    giorni = discord.ui.TextInput(label="Giorni", placeholder="Es. 7 o perma", required=True)

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        user_id, avatar = await get_roblox_data(self.nome.value)

        embed = discord.Embed(title="🔨 BAN", color=0xFF0000)
        if avatar:
            embed.set_thumbnail(url=avatar)
            embed.set_image(url=avatar)
        embed.add_field(name="👤 Nome Roblox", value=f"`{self.nome.value}`", inline=False)
        embed.add_field(name="📅 Giorni Ban", value=f"`{self.giorni.value}`", inline=True)
        embed.add_field(name="📝 MOTIVO", value=f"`{self.motivo.value}`", inline=False)
        embed.set_footer(text=f"Firmato da: {interaction.user.display_name} | {interaction.user.name}")
        embed.set_author(name=interaction.user.display_name, icon_url=interaction.user.display_avatar.url)

        forum = bot.get_channel(FORUM_CHANNEL_ID)
        if isinstance(forum, discord.ForumChannel):
            await forum.create_thread(name=f"BAN - {self.nome.value} - {self.giorni.value} giorni", content="Nuovo BAN", embed=embed)
        
        await interaction.followup.send(f"✅ Ban di **{self.nome.value}** pubblicato!", ephemeral=True)

# --- MODAL WARN ---
class WarnModal(discord.ui.Modal, title="WARN - Cittadino"):
    nome = discord.ui.TextInput(label="Nome Roblox", placeholder="Es. Gigitopo17", required=True)
    numero = discord.ui.TextInput(label="Numero Warn", placeholder="Es. 1 / 2 / 3", required=True)
    motivo = discord.ui.TextInput(label="Motivo", placeholder="Es. Fail RP", required=True)

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        user_id, avatar = await get_roblox_data(self.nome.value)

        embed = discord.Embed(title="⚠️ WARN", color=0xFFA500)
        if avatar:
            embed.set_thumbnail(url=avatar)
            embed.set_image(url=avatar)
        embed.add_field(name="👤 Nome Roblox", value=f"`{self.nome.value}`", inline=False)
        embed.add_field(name="🔢 Numero Warn", value=f"`{self.numero.value}`", inline=True)
        embed.add_field(name="📝 Motivo", value=f"`{self.motivo.value}`", inline=False)
        embed.set_footer(text=f"Firmato da: {interaction.user.display_name} | {interaction.user.name}")
        embed.set_author(name=interaction.user.display_name, icon_url=interaction.user.display_avatar.url)

        forum = bot.get_channel(FORUM_CHANNEL_ID)
        if isinstance(forum, discord.ForumChannel):
            await forum.create_thread(name=f"WARN {self.numero.value} - {self.nome.value}", content="Nuovo WARN", embed=embed)
        
        await interaction.followup.send(f"✅ Warn di **{self.nome.value}** pubblicato!", ephemeral=True)

# --- MODAL DISCORD ---
class DiscordModal(discord.ui.Modal, title="Cerca Discord"):
    nome = discord.ui.TextInput(label="Nome Discord", placeholder="Es. gigitopo17", required=True)

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)

        trovato = None
        for member in interaction.guild.members:
            if self.nome.value.lower() in member.name.lower() or self.nome.value.lower() in member.display_name.lower():
                trovato = member
                break

        if not trovato:
            await interaction.followup.send(f"❌ Non ho trovato **{self.nome.value}** nel server!", ephemeral=True)
            return

        embed = discord.Embed(title="👤 Profilo Discord", color=0x5865F2)
        embed.set_thumbnail(url=trovato.display_avatar.url)
        embed.set_image(url=trovato.display_avatar.url)
        embed.add_field(name="👤 Nome Discord", value=f"`{trovato.name}`", inline=False)
        embed.add_field(name="🏷️ Nickname nel server", value=f"`{trovato.display_name}`", inline=False)
        embed.add_field(name="🆔 ID", value=f"`{trovato.id}`", inline=False)
        embed.set_footer(text=f"Cercato da: {interaction.user.display_name}")
        embed.set_author(name=interaction.user.display_name, icon_url=interaction.user.display_avatar.url)

        forum = bot.get_channel(FORUM_CHANNEL_ID)
        if isinstance(forum, discord.ForumChannel):
            await forum.create_thread(name=f"DISCORD - {trovato.display_name}", content="Nuovo profilo Discord", embed=embed)

        await interaction.followup.send(f"✅ Profilo di **{trovato.display_name}** pubblicato!", ephemeral=True)

# --- BOTTONI ---
class BanWarnView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🔨 BAN", style=discord.ButtonStyle.red, custom_id="ban_btn")
    async def ban_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(BanModal())

    @discord.ui.button(label="⚠️ WARN", style=discord.ButtonStyle.primary, custom_id="warn_btn")
    async def warn_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(WarnModal())

    @discord.ui.button(label="👤 DISCORD", style=discord.ButtonStyle.green, custom_id="discord_btn")
    async def discord_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(DiscordModal())

@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")
    bot.add_view(BanWarnView())
    try:
        synced = await bot.tree.sync()
        print(f"Sync {len(synced)} comandi")
    except Exception as e:
        print(e)

@bot.tree.command(name="pannello", description="Manda il pannello Ban / Warn / Discord")
async def pannello(interaction: discord.Interaction):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("Non hai permessi!", ephemeral=True)
        return
    embed = discord.Embed(title="🛡️ Pannello Moderazione", description="Clicca un bottone per bannare, warnare o cercare un cittadino.", color=0x2b2d31)
    await interaction.response.send_message(embed=embed, view=BanWarnView())

bot.run(TOKEN)
