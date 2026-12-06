import discord
from discord.ext import commands
import aiohttp
import os

TOKEN = os.getenv("DISCORD_TOKEN")
FORUM_CHANNEL_ID = 1578887382617563230  # ╭🔨・ʙᴀɴ-ᴡᴀʀɴ - NUOVO FORUM
GUILD_ID = 1577793166525079592

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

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

# --- BOTTONE REVOCA BAN ---
class RevocaBanView(discord.ui.View):
    def __init__(self, nome_giocatore):
        super().__init__(timeout=None)
        self.nome_giocatore = nome_giocatore

    @discord.ui.button(label="✅ REVOCA BAN", style=discord.ButtonStyle.green, custom_id="revoca_ban_btn")
    async def revoca_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        button.disabled = True
        button.label = "✅ BAN REVOCATO"
        await interaction.response.edit_message(view=self)
        embed = discord.Embed(
            title="✅ BAN REVOCATO",
            description=f"{interaction.user.mention} ha revocato il ban di **{self.nome_giocatore}**\n\nIl giocatore **{self.nome_giocatore}** è stato **SBANNATO** e può tornare in città.",
            color=0x00FF00
        )
        embed.set_footer(text=f"Revocato da: {interaction.user.display_name}")
        embed.set_author(name=interaction.user.display_name, icon_url=interaction.user.display_avatar.url)
        await interaction.channel.send(content=f"{interaction.user.mention} ha revocato il ban di **{self.nome_giocatore}** - SBANNATO ✅", embed=embed)

# --- MODAL BAN ---
class BanModal(discord.ui.Modal, title="BAN - Cittadino"):
    nome = discord.ui.TextInput(label="Nome Roblox", placeholder="Es. Gigitopo17", required=True)
    motivo = discord.ui.TextInput(label="MOTIVO", placeholder="Es. Raid", required=True)
    giorni = discord.ui.TextInput(label="Giorni", placeholder="Es. 7 o perma", required=True)
    descrizione = discord.ui.TextInput(label="Cosa è successo? Spiega", placeholder="Es. Il cittadino è entrato in città e ha iniziato a...", style=discord.TextStyle.paragraph, required=True, max_length=1000)

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        user_id, avatar = await get_roblox_data(self.nome.value)
        embed = discord.Embed(
            title="🔨 BAN - CITTADINO ESPULSO DALLA CITTÀ",
            description=f"Si comunica ufficialmente che il cittadino **{self.nome.value}** è stato **BANNATO** dalla città.\n\nLa decisione è stata presa dallo staff dopo aver valutato la gravità di quanto accaduto.",
            color=0xFF0000
        )
        if avatar:
            embed.set_thumbnail(url=avatar)
            embed.set_image(url=avatar)
        embed.add_field(name="👤 Nome Roblox", value=f"`{self.nome.value}`", inline=False)
        embed.add_field(name="📅 Durata Ban", value=f"**{self.giorni.value} giorni** - Se c'è scritto perma è PERMANENTE.", inline=False)
        embed.add_field(name="📝 MOTIVO UFFICIALE", value=f"**{self.motivo.value}**", inline=False)
        embed.add_field(name="📖 COSA È SUCCESSO - SPIEGAZIONE COMPLETA", value=f"{self.descrizione.value}", inline=False)
        embed.add_field(name="⚖️ DECISIONE DELLO STAFF", value="Dopo aver controllato prove, clip e testimonianze, lo staff ha deciso di applicare il ban per mantenere la città pulita e rispettosa per tutti i cittadini.", inline=False)
        embed.set_footer(text=f"Firmato da: {interaction.user.display_name} | {interaction.user.name} | Staff Città")
        embed.set_author(name=interaction.user.display_name, icon_url=interaction.user.display_avatar.url)

        forum = bot.get_channel(FORUM_CHANNEL_ID)
        if isinstance(forum, discord.ForumChannel):
            await forum.create_thread(
                name=f"BAN - {self.nome.value} - {self.giorni.value} giorni",
                embed=embed,
                view=RevocaBanView(self.nome.value)
            )
        await interaction.followup.send(f"✅ Ban di **{self.nome.value}** pubblicato!", ephemeral=True)

# --- MODAL WARN ---
class WarnModal(discord.ui.Modal, title="WARN - Cittadino"):
    nome = discord.ui.TextInput(label="Nome Roblox", placeholder="Es. Gigitopo17", required=True)
    numero = discord.ui.TextInput(label="Numero Warn", placeholder="Es. 1 / 2 / 3", required=True)
    motivo = discord.ui.TextInput(label="Motivo", placeholder="Es. Fail RP", required=True)
    descrizione = discord.ui.TextInput(label="Cosa è successo? Spiega", placeholder="Es. Il cittadino durante l'RP ha...", style=discord.TextStyle.paragraph, required=True, max_length=1000)

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        user_id, avatar = await get_roblox_data(self.nome.value)
        embed = discord.Embed(
            title="⚠️ WARN - AVVISO UFFICIALE",
            description=f"Si comunica ufficialmente che il cittadino **{self.nome.value}** ha ricevuto un **WARN**.\n\nQuesto è un avviso ufficiale dello staff. Il cittadino è invitato a leggere attentamente cosa è successo e a non ripetere più questo comportamento.",
            color=0xFFA500
        )
        if avatar:
            embed.set_thumbnail(url=avatar)
            embed.set_image(url=avatar)
        embed.add_field(name="👤 Nome Roblox", value=f"`{self.nome.value}`", inline=False)
        embed.add_field(name="🔢 Numero Warn", value=f"Questo è il **Warn numero {self.numero.value}**", inline=False)
        embed.add_field(name="📝 MOTIVO UFFICIALE", value=f"**{self.motivo.value}**", inline=False)
        embed.add_field(name="📖 COSA È SUCCESSO - SPIEGAZIONE COMPLETA", value=f"{self.descrizione.value}", inline=False)
        embed.add_field(name="⚖️ COSA SUCCEDE ORA?", value="Al raggiungimento di 3 warn verrà bannato dalla città. Si consiglia di rileggere il regolamento e comportarsi correttamente in RP.", inline=False)
        embed.set_footer(text=f"Firmato da: {interaction.user.display_name} | {interaction.user.name} | Staff Città")
        embed.set_author(name=interaction.user.display_name, icon_url=interaction.user.display_avatar.url)

        forum = bot.get_channel(FORUM_CHANNEL_ID)
        if isinstance(forum, discord.ForumChannel):
            await forum.create_thread(
                name=f"WARN {self.numero.value} - {self.nome.value}",
                embed=embed
            )
        await interaction.followup.send(f"✅ Warn di **{self.nome.value}** pubblicato!", ephemeral=True)

# --- BOTTONI PANNELLO ---
class BanWarnView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="🔨 BAN", style=discord.ButtonStyle.red, custom_id="ban_btn")
    async def ban_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(BanModal())
    @discord.ui.button(label="⚠️ WARN", style=discord.ButtonStyle.primary, custom_id="warn_btn")
    async def warn_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(WarnModal())

@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")
    bot.add_view(BanWarnView())
    try:
        synced = await bot.tree.sync()
        print(f"Sync {len(synced)} comandi")
    except Exception as e:
        print(e)

@bot.tree.command(name="pannello", description="Manda il pannello Ban / Warn")
async def pannello(interaction: discord.Interaction):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("Non hai permessi!", ephemeral=True)
        return
    embed = discord.Embed(title="🛡️ Pannello Moderazione", description="Clicca un bottone per bannare o warnare un cittadino.", color=0x2b2d31)
    await interaction.response.send_message(embed=embed, view=BanWarnView())

bot.run(TOKEN)
