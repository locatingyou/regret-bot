import discord
from discord.ext import commands
import time

class Information(commands.Cog):
    """Information and utility commands"""
    
    def __init__(self, bot):
        self.bot = bot
    
    #@commands.command(name="ping", aliases=["latency"])
    async def ping(self, ctx):
        """Shows the current latency of the bot."""
        
        # Measure typing latency
        start = time.perf_counter()
        message = await ctx.send("🏓 Pinging...")
        end = time.perf_counter()
        
        # Calculate latencies
        api_latency = round(self.bot.latency * 1000)
        typing_latency = round((end - start) * 1000)
        
        embed = discord.Embed(
            title="🏓 Pong!",
            color=discord.Color.green()
        )
        
        embed.add_field(
            name="API Latency",
            value=f"`{api_latency}ms`",
            inline=True
        )
        
        embed.add_field(
            name="Bot Latency",
            value=f"`{typing_latency}ms`",
            inline=True
        )
        
        embed.set_footer(text=f"Requested by {ctx.author}", icon_url=ctx.author.display_avatar.url)
        embed.timestamp = discord.utils.utcnow()
        
        await message.edit(content=None, embed=embed)
    
    #@commands.command(name="botinfo", aliases=["info", "about"])
    async def botinfo(self, ctx):
        """Shows information about the bot."""
        
        # Calculate bot stats
        total_members = sum(guild.member_count for guild in self.bot.guilds)
        total_channels = sum(len(guild.channels) for guild in self.bot.guilds)
        
        embed = discord.Embed(
            title=f"About {self.bot.user.name}",
            description="A powerful Discord bot built with discord.py",
            color=discord.Color.from_str("#a6afe7")
        )
        
        embed.set_thumbnail(url=self.bot.user.display_avatar.url)
        
        embed.add_field(
            name="📊 Statistics",
            value=f"**Servers:** {len(self.bot.guilds)}\n"
                  f"**Users:** {total_members:,}\n"
                  f"**Channels:** {total_channels:,}",
            inline=True
        )
        
        embed.add_field(
            name="⚙️ System",
            value=f"**Latency:** {round(self.bot.latency * 1000)}ms\n"
                  f"**Discord.py:** {discord.__version__}",
            inline=True
        )
        
        embed.set_footer(text=f"Requested by {ctx.author}", icon_url=ctx.author.display_avatar.url)
        embed.timestamp = discord.utils.utcnow()
        
        await ctx.send(embed=embed)
    
    #@commands.command(name="serverinfo", aliases=["si", "server"])
    async def serverinfo(self, ctx):
        """Shows information about the current server."""
        
        guild = ctx.guild
        
        embed = discord.Embed(
            title=f"{guild.name}",
            color=discord.Color.from_str("#a6afe7")
        )
        
        if guild.icon:
            embed.set_thumbnail(url=guild.icon.url)
        
        # Server stats
        total_text = len(guild.text_channels)
        total_voice = len(guild.voice_channels)
        total_categories = len(guild.categories)
        
        embed.add_field(
            name="📊 Server Info",
            value=f"**Owner:** {guild.owner.mention}\n"
                  f"**Created:** <t:{int(guild.created_at.timestamp())}:R>\n"
                  f"**ID:** {guild.id}",
            inline=False
        )
        
        embed.add_field(
            name="👥 Members",
            value=f"**Total:** {guild.member_count}\n"
                  f"**Humans:** {len([m for m in guild.members if not m.bot])}\n"
                  f"**Bots:** {len([m for m in guild.members if m.bot])}",
            inline=True
        )
        
        embed.add_field(
            name="💬 Channels",
            value=f"**Text:** {total_text}\n"
                  f"**Voice:** {total_voice}\n"
                  f"**Categories:** {total_categories}",
            inline=True
        )
        
        embed.add_field(
            name="🎭 Other",
            value=f"**Roles:** {len(guild.roles)}\n"
                  f"**Emojis:** {len(guild.emojis)}\n"
                  f"**Boost Level:** {guild.premium_tier}",
            inline=True
        )
        
        embed.set_footer(text=f"Requested by {ctx.author}", icon_url=ctx.author.display_avatar.url)
        embed.timestamp = discord.utils.utcnow()
        
        await ctx.send(embed=embed)
    
    #@commands.command(name="userinfo", aliases=["ui", "whois"])
    async def userinfo(self, ctx, member: discord.Member = None):
        """Shows information about a user."""
        
        member = member or ctx.author
        
        embed = discord.Embed(
            title=f"User Info - {member}",
            color=member.color if member.color != discord.Color.default() else discord.Color.from_str("#a6afe7")()
        )
        
        embed.set_thumbnail(url=member.display_avatar.url)
        
        # User info
        embed.add_field(
            name="👤 General",
            value=f"**Username:** {member.name}\n"
                  f"**Display Name:** {member.display_name}\n"
                  f"**ID:** {member.id}\n"
                  f"**Bot:** {'Yes' if member.bot else 'No'}",
            inline=False
        )
        
        # Dates
        embed.add_field(
            name="📅 Dates",
            value=f"**Created:** <t:{int(member.created_at.timestamp())}:R>\n"
                  f"**Joined:** <t:{int(member.joined_at.timestamp())}:R>",
            inline=False
        )
        
        # Roles
        roles = [role.mention for role in member.roles[1:]]  # Skip @everyone
        if roles:
            embed.add_field(
                name=f"🎭 Roles [{len(roles)}]",
                value=" ".join(roles[:10]) + (f" (+{len(roles)-10} more)" if len(roles) > 10 else ""),
                inline=False
            )
        
        embed.set_footer(text=f"Requested by {ctx.author}", icon_url=ctx.author.display_avatar.url)
        embed.timestamp = discord.utils.utcnow()
        
        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Information(bot))