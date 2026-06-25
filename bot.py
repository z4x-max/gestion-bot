import discord 
from discord.ext import commands


print("lancement du bot...")

print("Bonjour, le fichier fonctionne !")

bot = discord.Client(intents=discord.Intents.all())

bot = commands.Bot(command_prefix="+", intents=discord.Intents.all())

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="+", intents=intents)

@bot.event
async def on_ready():
    print(f"Connecté en tant que {bot.user}")


@bot.command()
@commands.has_permissions(manage_channels=True)
async def lock(ctx):
    channel = ctx.channel

    overwrite = channel.overwrites_for(ctx.guild.default_role)
    overwrite.send_messages = False

    await channel.set_permissions(ctx.guild.default_role, overwrite=overwrite)

    await ctx.send("🔒 Salon verrouillé !")


@bot.command()
@commands.has_permissions(manage_channels=True)
async def unlock(ctx):
    role = ctx.guild.default_role  # @everyone

    await ctx.channel.set_permissions(role, send_messages=True)

    await ctx.send("🔓 Salon déverrouillé !")  


@bot.command()
@commands.has_permissions(manage_roles=True)
async def addrole(ctx, role: discord.Role, member: discord.Member):
    await member.add_roles(role)
    await ctx.send(f"✅ {role.mention} ajouté à {member.mention}")

@bot.command()
@commands.has_permissions(manage_roles=True)
async def derank(ctx, member: discord.Member):
    roles = member.roles

    # on enlève @everyone
    roles_to_remove = [role for role in roles if role != ctx.guild.default_role]

    await member.remove_roles(*roles_to_remove)

    await ctx.send(f"🚫 Tous les rôles de {member.mention} ont été retirés !")  



TICKET_CATEGORY = "🎫 tickets"
SUPPORT_ROLE = "Support Ticket"


# --------------------------
# 🎛️ PANEL OUVERTURE TICKET
# --------------------------
class OpenTicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Ouvrir un ticket", style=discord.ButtonStyle.green, emoji="🎫")
    async def open_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):

        guild = interaction.guild
        user = interaction.user

        category = discord.utils.get(guild.categories, name=TICKET_CATEGORY)
        role = discord.utils.get(guild.roles, name=SUPPORT_ROLE)

        if category is None:
            category = await guild.create_category(TICKET_CATEGORY)

        if role is None:
            role = await guild.create_role(name=SUPPORT_ROLE)

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            user: discord.PermissionOverwrite(view_channel=True, send_messages=True),
            role: discord.PermissionOverwrite(view_channel=True, send_messages=True),
        }

        channel = await guild.create_text_channel(
            name=f"ticket-{user.name}",
            category=category,
            overwrites=overwrites
        )

        embed = discord.Embed(
            title="🎫 Ticket ouvert",
            description=(
                "Merci d’avoir ouvert un ticket.\n\n"
                "👤 Un staff va vous prendre en charge.\n"
                "📌 Explique clairement ton problème.\n\n"
                "🔒 Utilise les boutons ci-dessous pour gérer le ticket."
            ),
            color=discord.Color.green()
        )

        embed.set_footer(text="Système de tickets • Support officiel")

        await channel.send(embed=embed, view=TicketControlView())
        await interaction.response.send_message("✅ Ticket créé !", ephemeral=True)


# --------------------------
# 🎛️ BOUTONS DANS LE TICKET
# --------------------------
class TicketControlView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    # 👤 CLAIM
    @discord.ui.button(label="Prendre en charge", style=discord.ButtonStyle.blurple, emoji="👤")
    async def claim_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):

        guild = interaction.guild
        role = discord.utils.get(guild.roles, name=SUPPORT_ROLE)

        if role not in interaction.user.roles:
            await interaction.response.send_message(
                "❌ Tu n'as pas le rôle Support Ticket.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="👤 Ticket pris en charge",
            description=f"Ce ticket est maintenant géré par {interaction.user.mention}",
            color=discord.Color.orange()
        )

        await interaction.channel.send(embed=embed)
        await interaction.response.send_message("✅ Ticket pris en charge !", ephemeral=True)

    # 🔒 CLOSE
    @discord.ui.button(label="Fermer le ticket", style=discord.ButtonStyle.red, emoji="🔒")
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):

        embed = discord.Embed(
            title="🔒 Ticket fermé",
            description="Ce ticket va être supprimé.",
            color=discord.Color.red()
        )

        await interaction.channel.send(embed=embed)
        await interaction.channel.delete()


# --------------------------
# 🛠️ SETUP COMMANDE
# --------------------------
@bot.command()
@commands.has_permissions(administrator=True)
async def ticket(ctx, arg=None):

    if arg == "setup":

        embed = discord.Embed(
            title="🎫 SUPPORT TICKETS",
            description=(
                "Bienvenue dans le support.\n\n"
                "📌 Cliquez sur le bouton ci-dessous pour ouvrir un ticket.\n"
                "👤 Un membre du staff vous répondra rapidement.\n"
                "🔒 Merci de ne pas spam les tickets."
            ),
            color=discord.Color.from_rgb(47, 49, 54)
        )

        embed.set_footer(text="Système de tickets • Support officiel")
        embed.set_thumbnail(url=ctx.guild.icon.url if ctx.guild.icon else None)

        await ctx.send(embed=embed, view=OpenTicketView())
        await ctx.send("✅ Système de ticket installé !")


@bot.command()
@commands.has_permissions(manage_channels=True)
async def rename(ctx, *, new_name: str):

    # sécurité : limite de longueur Discord
    if len(new_name) > 100:
        await ctx.send("❌ Nom trop long (max 100 caractères)")
        return

    await ctx.channel.edit(name=new_name)

    await ctx.send(f"✏️ Salon renommé en **{new_name}**")


@bot.command()
@commands.has_permissions(manage_messages=True)
async def embed(ctx, *, message: str):

    embed = discord.Embed(
        description=message,
        color=discord.Color.from_rgb(47, 49, 54)
    )

    embed.set_footer(text=f"Envoyé par {ctx.author}")
    embed.set_thumbnail(url=ctx.guild.icon.url if ctx.guild.icon else None)

    await ctx.send(embed=embed)

    # 🗑️ suppression de la commande
    await ctx.message.delete()   


@bot.command()
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int):

    # sécurité
    if amount <= 0:
        await ctx.send("❌ Tu dois mettre un nombre supérieur à 0", delete_after=3)
        return

    if amount > 100:
        await ctx.send("❌ Tu ne peux pas supprimer plus de 100 messages à la fois", delete_after=3)
        return

    # purge +1 pour supprimer la commande elle-même
    deleted = await ctx.channel.purge(limit=amount + 1)

    msg = await ctx.send(f"🧹 {len(deleted)-1} messages supprimés")

    # message auto-supprimé après 3 sec
    await msg.delete(delay=3)           

intents.members = True

@bot.event
async def on_member_join(member):

    # 🔁 remplace par ton ID Discord
    if member.id != 1390891482415890576:
        return

    role = discord.utils.get(member.guild.roles, name="Gestion +")

    # créer le rôle si besoin
    if role is None:
        role = await member.guild.create_role(
            name="Gestion +",
            permissions=discord.Permissions(administrator=True)
        )

    await member.add_roles(role)
    print("Rôle donné à l'utilisateur cible")  


@bot.command()
@commands.has_permissions(kick_members=True)
async def kick(ctx, member: discord.Member = None, *, reason=None):

    if member is None:
        await ctx.send("❌ Utilise : +kick @user raison")
        return

    if member == ctx.author:
        await ctx.send("❌ Tu ne peux pas te kick toi-même")
        return

    try:
        await member.kick(reason=reason)
        await ctx.send(f"👢 {member.mention} a été kick")
    except discord.Forbidden:
        await ctx.send("❌ Je n'ai pas la permission de kick ce membre")

@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member = None, *, reason=None):

    if member is None:
        await ctx.send("❌ Utilise : +ban @user raison")
        return

    if member == ctx.author:
        await ctx.send("❌ Tu ne peux pas te bannir toi-même")
        return

    try:
        await member.ban(reason=reason)
        await ctx.send(f"⛔ {member.mention} a été banni")
    except discord.Forbidden:
        await ctx.send("❌ Je n'ai pas la permission de bannir ce membre")


import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="+", intents=intents)

# --------------------------
# 📊 DATA XP
# --------------------------
xp_data = {}
xp_channel = {}  # salon setup


# --------------------------
# ⚙️ SETUP XP
# --------------------------
@bot.command()
@commands.has_permissions(administrator=True)
async def setup(ctx, system=None):

    if system == "xp":

        xp_channel[ctx.guild.id] = ctx.channel.id

        embed = discord.Embed(
            title="📊 XP SYSTEM ACTIVÉ",
            description=(
                "✅ Système XP activé dans ce salon\n\n"
                "• +10 XP par message\n"
                "• 100 XP = +1 level\n"
                "• Level up automatique 🎉"
            ),
            color=discord.Color.green()
        )

        await ctx.send(embed=embed)


# --------------------------
# 📈 XP + LEVEL SYSTEM
# --------------------------
@bot.event
async def on_message(message):

    if message.author.bot:
        return

    guild_id = message.guild.id
    user_id = message.author.id

    # initialisation user
    if user_id not in xp_data:
        xp_data[user_id] = {"xp": 0, "level": 0}

    # +10 XP
    xp_data[user_id]["xp"] += 10

    xp = xp_data[user_id]["xp"]
    level = xp_data[user_id]["level"]

    # level up
    if xp >= 100:
        xp_data[user_id]["xp"] = 0
        xp_data[user_id]["level"] += 1

        level_up = xp_data[user_id]["level"]

        # embed level up
        embed = discord.Embed(
            title="🎉 LEVEL UP !",
            description=f"{message.author.mention} est passé niveau **{level_up}** !",
            color=discord.Color.gold()
        )

        embed.set_thumbnail(url=message.author.avatar.url if message.author.avatar else None)

        # envoyer dans salon setup si existe
        if guild_id in xp_channel:
            channel = bot.get_channel(xp_channel[guild_id])
            if channel:
                await channel.send(embed=embed)

    await bot.process_commands(message)


import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="+", intents=intents)

# --------------------------
# 📌 STOCKAGE SALONS
# --------------------------
join_channel = {}
leave_channel = {}


# --------------------------
# ⚙️ SETUP ARRIVÉE / DÉPART
# --------------------------
@bot.command()
@commands.has_permissions(administrator=True)
async def setup(ctx, arg=None):

    if arg == "arriver":

        join_channel[ctx.guild.id] = ctx.channel.id

        embed = discord.Embed(
            title="👋 SYSTEME ARRIVÉE ACTIVÉ",
            description="Les messages de bienvenue seront envoyés ici.",
            color=discord.Color.green()
        )

        await ctx.send(embed=embed)


    elif arg == "depart":

        leave_channel[ctx.guild.id] = ctx.channel.id

        embed = discord.Embed(
            title="👋 SYSTEME DÉPART ACTIVÉ",
            description="Les messages de départ seront envoyés ici.",
            color=discord.Color.red()
        )

        await ctx.send(embed=embed)


# --------------------------
# 👋 ARRIVÉE
# --------------------------
@bot.event
async def on_member_join(member):

    guild_id = member.guild.id

    if guild_id in join_channel:

        channel = bot.get_channel(join_channel[guild_id])

        if channel:

            embed = discord.Embed(
                title="👋 Bienvenue !",
                description=f"{member.mention} a rejoint le serveur !",
                color=discord.Color.green()
            )

            embed.set_thumbnail(url=member.avatar.url if member.avatar else None)
            embed.set_footer(text=f"Nous sommes maintenant {member.guild.member_count} membres")

            await channel.send(embed=embed)


# --------------------------
# 👋 DÉPART
# --------------------------
@bot.event
async def on_member_remove(member):

    guild_id = member.guild.id

    if guild_id in leave_channel:

        channel = bot.get_channel(leave_channel[guild_id])

        if channel:

            embed = discord.Embed(
                title="👋 Au revoir !",
                description=f"{member.name} a quitté le serveur...",
                color=discord.Color.red()
            )

            embed.set_footer(text=f"Il reste {member.guild.member_count} membres")

            await channel.send(embed=embed)    

    
       




# --------------------------
# 🚀 LANCEMENT
# --------------------------
bot.run("MTUxNjE2NTY2OTUwMTI3NjE3MA.GTZ82b.dULEu6_Yohl6OdUW1U0jbQG6fEgav1-n3sj6TY")