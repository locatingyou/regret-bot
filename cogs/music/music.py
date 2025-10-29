import discord
from discord.ext import commands
import wavelink
from collections import deque
import random
from config import COLOR, APPROVE_EMOJI, DENY_EMOJI

class Music(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.queue = {}
        self.text_channels = {}
        self.loop_status = {}  # {guild_id: bool}

        # Aesthetic settings
        self.color = COLOR
        self.approve_emoji = APPROVE_EMOJI
        self.deny_emoji = DENY_EMOJI

    def get_queue(self, guild_id):
        if guild_id not in self.queue:
            self.queue[guild_id] = deque()
        return self.queue[guild_id]

    async def _play_next(self, player: wavelink.Player):
        """Play the next song in queue"""
        guild_id = player.guild.id
        queue = self.get_queue(guild_id)
        
        if len(queue) > 0:
            track = queue.popleft()
            await player.play(track)
            
            if guild_id in self.text_channels:
                channel = self.text_channels[guild_id]
                try:
                    embed = discord.Embed(
                        title="Now Playing",
                        description=f"**{track.title}**",
                        color=self.color
                    )
                    embed.add_field(name="Duration", value=f"{track.length // 60000}:{(track.length // 1000) % 60:02d}", inline=True)
                    embed.add_field(name="Author", value=track.author, inline=True)
                    if track.artwork:
                        embed.set_thumbnail(url=track.artwork)
                    await channel.send(embed=embed)
                except:
                    pass

    @commands.Cog.listener()
    async def on_wavelink_track_end(self, payload: wavelink.TrackEndEventPayload):
        """Event fired when a track ends"""
        player = payload.player
        guild_id = player.guild.id

        # 🔁 If loop is enabled, replay the same track
        if guild_id in self.loop_status and self.loop_status[guild_id]:
            current = payload.track
            if current:
                await player.play(current)
                if guild_id in self.text_channels:
                    channel = self.text_channels[guild_id]
                    embed = discord.Embed(
                        title="🔁 Looping",
                        description=f"**{current.title}** is looping again!",
                        color=self.color
                    )
                    embed.add_field(
                        name="Duration",
                        value=f"{current.length // 60000}:{(current.length // 1000) % 60:02d}",
                        inline=True
                    )
                    embed.add_field(name="Author", value=current.author, inline=True)
                    if current.artwork:
                        embed.set_thumbnail(url=current.artwork)
                    await channel.send(embed=embed)
                return

        # Otherwise, continue to next in queue
        await self._play_next(player)

    # 🎶 Basic Commands

    @commands.command(name='join', help='Joins your voice channel')
    async def join(self, ctx):
        if not ctx.author.voice:
            embed = discord.Embed(
                description=f"{self.deny_emoji} You are not connected to a voice channel!",
                color=self.color
            )
            await ctx.send(embed=embed)
            return
        
        channel = ctx.author.voice.channel
        
        if ctx.voice_client:
            await ctx.voice_client.move_to(channel)
        else:
            await channel.connect(cls=wavelink.Player)
        
        embed = discord.Embed(
            description=f"{self.approve_emoji} Joined **{channel.name}**",
            color=self.color
        )
        await ctx.send(embed=embed)
    
    @commands.command(name='play', aliases=["p"], help='Plays a song from YouTube (URL or search)')
    async def play(self, ctx, *, query: str):
        self.text_channels[ctx.guild.id] = ctx.channel
        
        if not ctx.voice_client:
            if ctx.author.voice:
                await ctx.author.voice.channel.connect(cls=wavelink.Player)
            else:
                embed = discord.Embed(
                    description=f"{self.deny_emoji} You need to be in a voice channel!",
                    color=self.color
                )
                await ctx.send(embed=embed)
                return
        
        vc: wavelink.Player = ctx.voice_client
        
        async with ctx.typing():
            try:
                tracks = await wavelink.Playable.search(query)
                
                if not tracks:
                    embed = discord.Embed(
                        description=f"{self.deny_emoji} No results found.",
                        color=self.color
                    )
                    return await ctx.send(embed=embed)
                
                guild_id = ctx.guild.id
                
                # Check if it's a playlist
                if isinstance(tracks, wavelink.Playlist):
                    playlist = tracks
                    
                    if vc.playing:
                        # Add all tracks to queue
                        self.get_queue(guild_id).extend(playlist.tracks)
                        embed = discord.Embed(
                            title="📋 Playlist Added to Queue",
                            description=f"**{playlist.name}**\nAdded **{len(playlist.tracks)}** tracks to queue",
                            color=self.color
                        )
                        embed.set_footer(text=f"Requested by {ctx.author.name}", icon_url=ctx.author.display_avatar.url)
                        await ctx.send(embed=embed)
                    else:
                        # Play first track, add rest to queue
                        await vc.play(playlist.tracks[0])
                        if len(playlist.tracks) > 1:
                            self.get_queue(guild_id).extend(playlist.tracks[1:])
                        
                        embed = discord.Embed(
                            title="📋 Playing Playlist",
                            description=f"**{playlist.name}**\nNow playing **{playlist.tracks[0].title}**",
                            color=self.color
                        )
                        embed.add_field(name="Duration", value=f"{playlist.tracks[0].length // 60000}:{(playlist.tracks[0].length // 1000) % 60:02d}", inline=True)
                        embed.add_field(name="Total Tracks", value=f"{len(playlist.tracks)}", inline=True)
                        embed.set_footer(text=f"Requested by {ctx.author.name}", icon_url=ctx.author.display_avatar.url)
                        if playlist.tracks[0].artwork:
                            embed.set_thumbnail(url=playlist.tracks[0].artwork)
                        await ctx.send(embed=embed)
                else:
                    # Single track
                    if isinstance(tracks, list):
                        track = tracks[0]
                    else:
                        track = tracks
                    
                    if vc.playing:
                        self.get_queue(guild_id).append(track)
                        embed = discord.Embed(
                            title="Added to Queue",
                            description=f"**{track.title}**",
                            color=self.color
                        )
                        embed.set_footer(text=f"Requested by {ctx.author.name}", icon_url=ctx.author.display_avatar.url)
                        await ctx.send(embed=embed)
                    else:
                        await vc.play(track)
                        embed = discord.Embed(
                            title="Now Playing",
                            description=f"**{track.title}**",
                            color=self.color
                        )
                        embed.add_field(name="Duration", value=f"{track.length // 60000}:{(track.length // 1000) % 60:02d}", inline=True)
                        embed.add_field(name="Author", value=track.author, inline=True)
                        embed.set_footer(text=f"Requested by {ctx.author.name}", icon_url=ctx.author.display_avatar.url)
                        if track.artwork:
                            embed.set_thumbnail(url=track.artwork)
                        await ctx.send(embed=embed)
                    
            except Exception as e:
                embed = discord.Embed(
                    description=f"{self.deny_emoji} An error occurred: {str(e)}",
                    color=self.color
                )
                await ctx.send(embed=embed)

    @commands.command(name='pause', help='Pauses the current song')
    async def pause(self, ctx):
        vc: wavelink.Player = ctx.voice_client
        
        if vc and vc.playing:
            await vc.pause(True)
            embed = discord.Embed(
                description=f"{self.approve_emoji} Paused",
                color=self.color
            )
            await ctx.send(embed=embed)
        else:
            embed = discord.Embed(
                description=f"{self.deny_emoji} Nothing is playing right now.",
                color=self.color
            )
            await ctx.send(embed=embed)

    @commands.command(name='resume', help='Resumes the paused song')
    async def resume(self, ctx):
        vc: wavelink.Player = ctx.voice_client
        
        if vc and vc.paused:
            await vc.pause(False)
            embed = discord.Embed(
                description=f"{self.approve_emoji} Resumed",
                color=self.color
            )
            await ctx.send(embed=embed)
        else:
            embed = discord.Embed(
                description=f"{self.deny_emoji} Nothing is paused right now.",
                color=self.color
            )
            await ctx.send(embed=embed)

    @commands.command(name='skip', help='Skips the current song')
    async def skip(self, ctx):
        vc: wavelink.Player = ctx.voice_client
        
        if vc and vc.playing:
            await vc.stop()  # stop current track to trigger _play_next
            embed = discord.Embed(
                description=f"{self.approve_emoji} Skipped",
                color=self.color
            )
            await ctx.send(embed=embed)
        else:
            embed = discord.Embed(
                description=f"{self.deny_emoji} Nothing is playing right now.",
                color=self.color
            )
            await ctx.send(embed=embed)

    @commands.command(name='stop', help='Stops playing and clears the queue')
    async def stop(self, ctx):
        vc: wavelink.Player = ctx.voice_client
        guild_id = ctx.guild.id
        
        self.get_queue(guild_id).clear()
        self.loop_status[guild_id] = False  # also stop looping
        
        if vc:
            await vc.stop()
            embed = discord.Embed(
                description=f"{self.approve_emoji} Stopped and cleared queue",
                color=self.color
            )
            await ctx.send(embed=embed)
        else:
            embed = discord.Embed(
                description=f"{self.deny_emoji} Not connected to a voice channel.",
                color=self.color
            )
            await ctx.send(embed=embed)

    @commands.command(name='queue', help='Shows the current queue')
    async def show_queue(self, ctx):
        vc = ctx.voice_client
        queue = self.get_queue(ctx.guild.id)
        
        embed = discord.Embed(title="🎵 Music Queue", color=self.color)
        
        # Now Playing
        if vc and vc.current:
            mins = vc.current.length // 60000
            secs = (vc.current.length // 1000) % 60
            embed.add_field(
                name="Now Playing",
                value=f"**{vc.current.title}** `[{mins}:{secs:02d}]`",
                inline=False
            )
        else:
            embed.add_field(name="Now Playing", value="*Nothing playing*", inline=False)
        
        # Queue
        if queue:
            lines = []
            for i, track in enumerate(queue, 1):
                mins = track.length // 60000
                secs = (track.length // 1000) % 60
                lines.append(f"**{i}.** {track.title} `[{mins}:{secs:02d}]`")
            
            embed.add_field(
                name=f"Up Next • {len(queue)} track{'s' if len(queue) != 1 else ''}",
                value="\n".join(lines)[:1024],
                inline=False
            )
        else:
            embed.add_field(name="Up Next", value="*Queue is empty*", inline=False)
        
        embed.set_footer(text=f"Requested by {ctx.author.name}", icon_url=ctx.author.display_avatar.url)
        await ctx.send(embed=embed)

    @commands.command(name='leave', help='Disconnects the bot from voice channel')
    async def leave(self, ctx):
        vc: wavelink.Player = ctx.voice_client
        
        if vc:
            guild_id = ctx.guild.id
            self.get_queue(guild_id).clear()
            self.loop_status[guild_id] = False
            await vc.disconnect()
            embed = discord.Embed(
                description=f"{self.approve_emoji} Disconnected",
                color=self.color
            )
            await ctx.send(embed=embed)
        else:
            embed = discord.Embed(
                description=f"{self.deny_emoji} I'm not in a voice channel.",
                color=self.color
            )
            await ctx.send(embed=embed)

    @commands.command(name='volume', help='Changes the volume (0-100)')
    async def volume(self, ctx, volume: int):
        vc: wavelink.Player = ctx.voice_client
        
        if not vc:
            embed = discord.Embed(
                description=f"{self.deny_emoji} Not connected to a voice channel.",
                color=self.color
            )
            await ctx.send(embed=embed)
            return
        
        if 0 <= volume <= 100:
            await vc.set_volume(volume)
            embed = discord.Embed(
                description=f"{self.approve_emoji} Volume set to **{volume}%**",
                color=self.color
            )
            await ctx.send(embed=embed)
        else:
            embed = discord.Embed(
                description=f"{self.deny_emoji} Volume must be between 0 and 100.",
                color=self.color
            )
            await ctx.send(embed=embed)

    # 🔁 Loop Command
    @commands.command(name='loop', help='Toggles looping the current song (on/off)')
    async def loop(self, ctx, mode: str = None):
        guild_id = ctx.guild.id

        if not ctx.voice_client or not ctx.voice_client.playing:
            embed = discord.Embed(
                description=f"{self.deny_emoji} Nothing is currently playing.",
                color=self.color
            )
            await ctx.send(embed=embed)
            return

        if mode is None:
            current_state = self.loop_status.get(guild_id, False)
            status = "enabled" if current_state else "disabled"
            embed = discord.Embed(
                description=f"🔁 Loop is currently **{status}**.\nUse `!loop on` or `!loop off` to change it.",
                color=self.color
            )
            await ctx.send(embed=embed)
            return

        if mode.lower() == "on":
            self.loop_status[guild_id] = True
            embed = discord.Embed(
                description=f"{self.approve_emoji} Looping **enabled** — the current song will repeat!",
                color=self.color
            )
            await ctx.send(embed=embed)

        elif mode.lower() == "off":
            self.loop_status[guild_id] = False
            embed = discord.Embed(
                description=f"{self.approve_emoji} Looping **disabled.**",
                color=self.color
            )
            await ctx.send(embed=embed)

        else:
            embed = discord.Embed(
                description=f"{self.deny_emoji} Invalid option. Use `on` or `off`.",
                color=self.color
            )
            await ctx.send(embed=embed)

    @commands.command(name='shuffle', help='Shuffles the queue')
    async def shuffle(self, ctx):
        vc = ctx.voice_client
        
        if not vc:
            return await ctx.send("❌ I'm not connected to a voice channel!")
        
        queue = self.get_queue(ctx.guild.id)
        
        if len(queue) < 2:
            return await ctx.send("❌ Not enough tracks in queue to shuffle!")
        
        random.shuffle(queue)
        
        embed = discord.Embed(
            title="🔀 Queue Shuffled",
            description=f"Shuffled **{len(queue)}** tracks",
            color=self.color
        )
        await ctx.send(embed=embed)
    
    @commands.command(name='bassboost', help='Toggles bass boost')
    async def bassboost(self, ctx, level: int = None):
        vc = ctx.voice_client
        
        if not vc:
            return await ctx.send("❌ I'm not connected to a voice channel!")
        
        if not vc.playing:
            return await ctx.send("❌ Nothing is currently playing!")
        
        # If no level provided, toggle off
        if level is None:
            filters = vc.filters
            filters.equalizer.reset()
            await vc.set_filters(filters)
            
            embed = discord.Embed(
                title="🔊 Bass Boost Disabled",
                description="Bass boost has been turned off",
                color=self.color
            )
            return await ctx.send(embed=embed)
        
        # Validate level
        if level < 1 or level > 5:
            return await ctx.send("❌ Bass boost level must be between 1-5!")
        
        # Apply bass boost
        filters = vc.filters
        
        # Boost low frequencies based on level
        boost_values = {
            1: 0.15,
            2: 0.25,
            3: 0.35,
            4: 0.45,
            5: 0.60
        }
        
        boost = boost_values[level]
        
        # Set equalizer for bass frequencies (0-4 are bass ranges)
        filters.equalizer.set(band=0, gain=boost)
        filters.equalizer.set(band=1, gain=boost)
        filters.equalizer.set(band=2, gain=boost * 0.75)
        filters.equalizer.set(band=3, gain=boost * 0.5)
        
        await vc.set_filters(filters)
        
        embed = discord.Embed(
            title="🔊 Bass Boost Enabled",
            description=f"Bass boost set to level **{level}**/5",
            color=self.color
        )
        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Music(bot))