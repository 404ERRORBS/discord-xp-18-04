import discord
from discord.ext import commands, tasks
from discord import app_commands
from flask import Flask
from threading import Thread
import os
import json
from pathlib import Path
from typing import Optional
from datetime import datetime, timedelta
import asyncio
import re
import random

CHEF_ID = int(os.environ.get("CHEF_ID", "1273760276466106539"))
ADMIN_ROLE_ID = int(os.environ.get("ADMIN_ROLE_ID", "1407802972414541935"))
XP_MANAGER_ROLE_ID = int(os.environ.get("XP_MANAGER_ROLE_ID", "1432378602346905780"))
XP_MANAGER_PLUS_ROLE_ID = 1433213606409011320
EMOJI_DON = os.environ.get("EMOJI_DON", "<:XP:1432103672761815252>")
DATA_FILE = "xp_data.json"
MESSAGE_TRACKER_FILE = "message_tracker.json"
INVENTORY_FILE = "inventory_data.json"
BOOSTERS_FILE = "boosters_data.json"
INVITER_TRACKER_FILE = "inviter_tracker.json"
COMMAND_SETTINGS_FILE = "command_settings.json"
DAILY_COOLDOWNS_FILE = "daily_cooldowns.json"
XP_REACTIONS_FILE = "xp_reactions.json"
XP_CONFIG_FILE = "xp_config.json"
XP_CHANNELS_FILE = "xp_channels.json"
XP_REACTION_ENABLED_FILE = "xp_reaction_enabled.json"
SHOP_ITEMS_FILE = "shop_items.json"
EVENTS_STATE_FILE = "events_state.json"
XP_REACTION_TIMER_FILE = "xp_reaction_timer.json"
DAILY_XP_TRACKER_FILE = "daily_xp_tracker.json"
XP_MANAGER_PLUS_SETTINGS_FILE = "xp_manager_plus_settings.json"

LOG_CHANNEL_ID = 1482363125146718269
COMMAND_CHANNELS_FILE = "command_channels.json"
DAILY_REMINDER_CONFIG_FILE = "daily_reminder_config.json"
DAILY_REMINDER_ROLE_ID = 1482374067540725822
DAILY_REMINDER_CHANNEL_ID = 1407820573001646122
XP_INFO_CHANNEL_ID = 1407825457809854665

XP_CHANNELS = [1409156083859193949, 1407817830279151766, 1407820173657903113]
XP_NOTIFICATION_CHANNEL = 1432175287948542063
BOOST_NOTIFICATION_CHANNEL = 1407815433100202025
BACKUP_CHANNEL_ID = 1432482977497088030
BACKUP_INTERVAL_MINUTES = 15

def load_xp():
    if Path(DATA_FILE).exists():
        try:
            with open(DATA_FILE, 'r') as f:
                data = json.load(f)
                return {int(k): v for k, v in data.items()}
        except json.JSONDecodeError:
            return {}
    return {}

def save_xp(xp_dict):
    with open(DATA_FILE, 'w') as f:
        json.dump(xp_dict, f, indent=2)

def load_message_tracker():
    if Path(MESSAGE_TRACKER_FILE).exists():
        try:
            with open(MESSAGE_TRACKER_FILE, 'r') as f:
                data = json.load(f)
                return {int(k): v for k, v in data.items()}
        except json.JSONDecodeError:
            return {}
    return {}

def save_message_tracker(tracker_dict):
    with open(MESSAGE_TRACKER_FILE, 'w') as f:
        json.dump(tracker_dict, f, indent=2)

def load_inventory():
    if Path(INVENTORY_FILE).exists():
        try:
            with open(INVENTORY_FILE, 'r') as f:
                data = json.load(f)
                return {int(k): v for k, v in data.items()}
        except json.JSONDecodeError:
            return {}
    return {}

def save_inventory(inventory_dict):
    with open(INVENTORY_FILE, 'w') as f:
        json.dump(inventory_dict, f, indent=2)

def load_boosters():
    if Path(BOOSTERS_FILE).exists():
        try:
            with open(BOOSTERS_FILE, 'r') as f:
                data = json.load(f)
                return {int(k): v for k, v in data.items()}
        except json.JSONDecodeError:
            return {}
    return {}

def save_boosters(boosters_dict):
    with open(BOOSTERS_FILE, 'w') as f:
        json.dump(boosters_dict, f, indent=2)

def load_inviter_tracker():
    if Path(INVITER_TRACKER_FILE).exists():
        try:
            with open(INVITER_TRACKER_FILE, 'r') as f:
                data = json.load(f)
                return {int(k): int(v) for k, v in data.items()}
        except json.JSONDecodeError:
            return {}
    return {}

def save_inviter_tracker(tracker_dict):
    with open(INVITER_TRACKER_FILE, 'w') as f:
        json.dump(tracker_dict, f, indent=2)

def load_command_settings():
    if Path(COMMAND_SETTINGS_FILE).exists():
        try:
            with open(COMMAND_SETTINGS_FILE, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}
    return {}

def save_command_settings(settings_dict):
    with open(COMMAND_SETTINGS_FILE, 'w') as f:
        json.dump(settings_dict, f, indent=2)

def load_daily_cooldowns():
    if Path(DAILY_COOLDOWNS_FILE).exists():
        try:
            with open(DAILY_COOLDOWNS_FILE, 'r') as f:
                data = json.load(f)
                return {int(k): v for k, v in data.items()}
        except json.JSONDecodeError:
            return {}
    return {}

def save_daily_cooldowns(cooldowns_dict):
    with open(DAILY_COOLDOWNS_FILE, 'w') as f:
        json.dump(cooldowns_dict, f, indent=2)

def load_xp_reactions():
    if Path(XP_REACTIONS_FILE).exists():
        try:
            with open(XP_REACTIONS_FILE, 'r') as f:
                data = json.load(f)
                return {int(k): v for k, v in data.items()}
        except json.JSONDecodeError:
            return {}
    return {}

def save_xp_reactions(reactions_dict):
    with open(XP_REACTIONS_FILE, 'w') as f:
        json.dump(reactions_dict, f, indent=2)

def load_xp_config():
    if Path(XP_CONFIG_FILE).exists():
        try:
            with open(XP_CONFIG_FILE, 'r') as f:
                config = json.load(f)
                if "xp_limit" in config and "daily_xp_limit" not in config:
                    config["daily_xp_limit"] = config.get("xp_limit")
                    del config["xp_limit"]
                return config
        except json.JSONDecodeError:
            return {}
    return {
        "xp_per_message": 1,
        "max_xp_per_hour": 5,
        "daily_xp_reward": 20,
        "emoji_xp_amount": 50,
        "xp_invitation": 25,
        "xp_boost": 500,
        "emoji_xp_cooldown_hours": 1,
        "daily_xp_limit": None,
        "timezone_offset": 0
    }

def save_xp_config(config_dict):
    with open(XP_CONFIG_FILE, 'w') as f:
        json.dump(config_dict, f, indent=2)

def load_xp_channels():
    if Path(XP_CHANNELS_FILE).exists():
        try:
            with open(XP_CHANNELS_FILE, 'r') as f:
                data = json.load(f)
                return [int(ch) for ch in data]
        except (json.JSONDecodeError, ValueError):
            return []
    return []

def save_xp_channels(channels_list):
    with open(XP_CHANNELS_FILE, 'w') as f:
        json.dump(channels_list, f, indent=2)

def load_xp_reaction_enabled():
    if Path(XP_REACTION_ENABLED_FILE).exists():
        try:
            with open(XP_REACTION_ENABLED_FILE, 'r') as f:
                data = json.load(f)
                return data.get("enabled", True)
        except (json.JSONDecodeError, KeyError):
            return True
    return True

def save_xp_reaction_enabled(enabled):
    with open(XP_REACTION_ENABLED_FILE, 'w') as f:
        json.dump({"enabled": enabled}, f, indent=2)

def load_shop_items():
    if Path(SHOP_ITEMS_FILE).exists():
        try:
            with open(SHOP_ITEMS_FILE, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}
    return {
        "1": {"name": "💬 Discord add", "price": 500},
        "2": {"name": "🎮 Brawl Stars add", "price": 1000}
    }

def save_shop_items(items_dict):
    with open(SHOP_ITEMS_FILE, 'w') as f:
        json.dump(items_dict, f, indent=2)

def load_events_state():
    if Path(EVENTS_STATE_FILE).exists():
        try:
            with open(EVENTS_STATE_FILE, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}
    return {
        "event": {"enabled": False, "expires_at": None, "xp_reward": 100, "cooldown_hours": 24},
        "gift": {"enabled": False, "expires_at": None, "xp_reward": 50, "cooldown_hours": 12}
    }

def save_events_state(state_dict):
    with open(EVENTS_STATE_FILE, 'w') as f:
        json.dump(state_dict, f, indent=2)

def load_xp_reaction_timer():
    if Path(XP_REACTION_TIMER_FILE).exists():
        try:
            with open(XP_REACTION_TIMER_FILE, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}
    return {"enabled": True, "expires_at": None}

def save_xp_reaction_timer(timer_dict):
    with open(XP_REACTION_TIMER_FILE, 'w') as f:
        json.dump(timer_dict, f, indent=2)

def load_daily_xp_tracker():
    if Path(DAILY_XP_TRACKER_FILE).exists():
        try:
            with open(DAILY_XP_TRACKER_FILE, 'r') as f:
                data = json.load(f)
                return {
                    "date": data.get("date"),
                    "users": {int(k): v for k, v in data.get("users", {}).items()}
                }
        except json.JSONDecodeError:
            return {"date": None, "users": {}}
    return {"date": None, "users": {}}

def save_daily_xp_tracker(tracker_dict):
    with open(DAILY_XP_TRACKER_FILE, 'w') as f:
        json.dump(tracker_dict, f, indent=2)

def load_xp_manager_plus_settings():
    if Path(XP_MANAGER_PLUS_SETTINGS_FILE).exists():
        try:
            with open(XP_MANAGER_PLUS_SETTINGS_FILE, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {"enabled": True}
    return {"enabled": True}

def save_xp_manager_plus_settings(settings_dict):
    with open(XP_MANAGER_PLUS_SETTINGS_FILE, 'w') as f:
        json.dump(settings_dict, f, indent=2)

def load_command_channels():
    if Path(COMMAND_CHANNELS_FILE).exists():
        try:
            with open(COMMAND_CHANNELS_FILE, 'r') as f:
                data = json.load(f)
                return [int(c) for c in data]
        except (json.JSONDecodeError, ValueError):
            return []
    return []

def save_command_channels(channels_list):
    with open(COMMAND_CHANNELS_FILE, 'w') as f:
        json.dump(channels_list, f, indent=2)

DEFAULT_DAILY_REMINDER_MESSAGE = "# Don't forget to use `/daily` to claim **[daily_xp_amount]** [emoji_xp] !\n<@&1482374067540725822>"

def load_daily_reminder_config():
    if Path(DAILY_REMINDER_CONFIG_FILE).exists():
        try:
            with open(DAILY_REMINDER_CONFIG_FILE, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}
    return {}

def save_daily_reminder_config(cfg):
    with open(DAILY_REMINDER_CONFIG_FILE, 'w') as f:
        json.dump(cfg, f, indent=2)

def format_daily_reminder_message(template: str) -> str:
    daily_xp = xp_config.get("daily_xp_reward", xp_config.get("xp_daily", 100))
    return (template
            .replace("[daily_xp_amount]", str(daily_xp))
            .replace("[emoji_xp]", EMOJI_DON)
            .replace("[emoji]", EMOJI_DON))


class ConfirmView(discord.ui.View):
    def __init__(self, author_id: int, timeout: float = 30.0):
        super().__init__(timeout=timeout)
        self.value = None
        self.author_id = author_id

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.author_id:
            await interaction.response.send_message("You can't use these buttons!", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Confirm ✅", style=discord.ButtonStyle.green)
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.value = True
        self.stop()
        await interaction.response.defer()

    @discord.ui.button(label="Cancel ❌", style=discord.ButtonStyle.red)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.value = False
        self.stop()
        await interaction.response.defer()


async def log_admin_action(interaction: discord.Interaction, action: str, details: str = ""):
    try:
        log_channel = bot.get_channel(LOG_CHANNEL_ID)
        if not log_channel:
            return
        embed = discord.Embed(color=0x5865F2, timestamp=datetime.now())
        avatar = interaction.user.display_avatar.url if interaction.user.display_avatar else None
        embed.set_author(name=interaction.user.display_name, icon_url=avatar)
        cmd_name = interaction.command.name if interaction.command else "unknown"
        embed.add_field(name="📋 Commande", value=f"`/{cmd_name}`", inline=True)
        embed.add_field(name="📍 Salon", value=f"{interaction.channel.mention}", inline=True)
        embed.add_field(name="✅ Action", value=action, inline=False)
        if details:
            embed.add_field(name="📝 Détails", value=details, inline=False)
        await log_channel.send(embed=embed)
    except Exception as e:
        print(f"❌ Log error: {e}")

def get_current_date():
    tz_offset = xp_config.get("timezone_offset", 0)
    current_time = datetime.now() + timedelta(hours=tz_offset)
    return current_time.strftime("%Y-%m-%d")

def check_and_reset_daily_xp():
    global daily_xp_tracker
    current_date = get_current_date()
    if daily_xp_tracker["date"] != current_date:
        daily_xp_tracker = {"date": current_date, "users": {}}
        save_daily_xp_tracker(daily_xp_tracker)
        print(f"🔄 Daily XP tracker reset for new day: {current_date}")

def can_add_xp(user_id, amount):
    if amount <= 0:
        return True, amount
    daily_limit = xp_config.get("daily_xp_limit")
    if daily_limit is None:
        return True, amount
    check_and_reset_daily_xp()
    current_daily_xp = daily_xp_tracker["users"].get(user_id, 0)
    if current_daily_xp >= daily_limit:
        return False, 0
    max_allowed = daily_limit - current_daily_xp
    actual_amount = min(amount, max_allowed)
    return True, actual_amount

def add_xp_to_tracker(user_id, amount):
    if amount > 0:
        check_and_reset_daily_xp()
        daily_xp_tracker["users"][user_id] = daily_xp_tracker["users"].get(user_id, 0) + amount
        save_daily_xp_tracker(daily_xp_tracker)

ALL_JSON_FILES = [
    DATA_FILE, MESSAGE_TRACKER_FILE, INVENTORY_FILE, BOOSTERS_FILE,
    INVITER_TRACKER_FILE, COMMAND_SETTINGS_FILE, DAILY_COOLDOWNS_FILE,
    XP_REACTIONS_FILE, XP_CONFIG_FILE, XP_CHANNELS_FILE,
    XP_REACTION_ENABLED_FILE, SHOP_ITEMS_FILE, EVENTS_STATE_FILE,
    XP_REACTION_TIMER_FILE, DAILY_XP_TRACKER_FILE,
    XP_MANAGER_PLUS_SETTINGS_FILE, COMMAND_CHANNELS_FILE, DAILY_REMINDER_CONFIG_FILE
]

async def backup_to_discord():
    try:
        channel = bot.get_channel(BACKUP_CHANNEL_ID)
        if not channel:
            print(f"❌ Backup channel not found (ID: {BACKUP_CHANNEL_ID})")
            return
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        files_to_send = [f for f in ALL_JSON_FILES if Path(f).exists()]
        if files_to_send:
            total_files = len(files_to_send)
            batch_size = 10
            for i in range(0, total_files, batch_size):
                batch = files_to_send[i:i + batch_size]
                discord_files = [discord.File(f) for f in batch]
                if i == 0:
                    await channel.send(
                        f"🔄 **Automatic Backup** - {timestamp}\n"
                        f"📦 {total_files} files saved (batch {i//batch_size + 1}/{(total_files + batch_size - 1)//batch_size})",
                        files=discord_files
                    )
                else:
                    await channel.send(
                        f"📦 Batch {i//batch_size + 1}/{(total_files + batch_size - 1)//batch_size}",
                        files=discord_files
                    )
            print(f"✅ Backup completed: {total_files} files sent to Discord")
        else:
            print("⚠️ No JSON files to backup")
    except Exception as e:
        print(f"❌ Backup error: {e}")

async def restore_from_discord():
    try:
        channel = bot.get_channel(BACKUP_CHANNEL_ID)
        if not channel:
            print(f"❌ Backup channel not found (ID: {BACKUP_CHANNEL_ID})")
            return
        print("🔍 Looking for backups in Discord...")
        messages_to_restore = []
        total_batches = None
        found_first_batch = False
        async for message in channel.history(limit=50):
            if message.author == bot.user and message.attachments:
                content = message.content.lower()
                if not found_first_batch:
                    if "batch" in content:
                        batch_match = re.search(r'batch\s+(\d+)/(\d+)', content)
                        if batch_match:
                            current_batch = int(batch_match.group(1))
                            total_batches = int(batch_match.group(2))
                            if current_batch == total_batches:
                                found_first_batch = True
                                messages_to_restore.append(message)
                                print(f"📥 Found backup from {message.created_at} (batch {current_batch}/{total_batches})")
                    else:
                        messages_to_restore.append(message)
                        print(f"📥 Found single-batch backup from {message.created_at}")
                        break
                elif found_first_batch and len(messages_to_restore) < total_batches:
                    if "batch" in content:
                        batch_match = re.search(r'batch\s+(\d+)/(\d+)', content)
                        if batch_match:
                            current_batch = int(batch_match.group(1))
                            messages_to_restore.append(message)
                            print(f"📥 Found batch {current_batch}/{total_batches}")
                            if len(messages_to_restore) >= total_batches:
                                break
        if messages_to_restore:
            total_files = 0
            for message in reversed(messages_to_restore):
                for attachment in message.attachments:
                    if attachment.filename.endswith('.json'):
                        file_path = Path(attachment.filename)
                        await attachment.save(file_path)
                        total_files += 1
                        print(f"  ✅ Restored: {attachment.filename}")
            print(f"🎉 Backup restoration completed! {total_files} file(s) restored")
            if total_files < len(ALL_JSON_FILES):
                print(f"⚠️ Warning: Only {total_files}/{len(ALL_JSON_FILES)} files restored.")
        else:
            print("ℹ️ No backup found in Discord, using existing files")
    except Exception as e:
        print(f"❌ Restore error: {e}")

async def disable_xp_reaction_timer():
    global xp_reaction_enabled, xp_reaction_timer
    xp_reaction_enabled = False
    xp_reaction_timer["enabled"] = False
    xp_reaction_timer["expires_at"] = None
    save_xp_reaction_enabled(False)
    save_xp_reaction_timer(xp_reaction_timer)
    print("⏰ XP Reaction timer expired - disabled")

async def disable_event_timer(event_name):
    global events_state
    events_state[event_name]["enabled"] = False
    events_state[event_name]["expires_at"] = None
    save_events_state(events_state)
    print(f"⏰ {event_name.capitalize()} timer expired - disabled")

async def schedule_xp_reaction_disable(minutes):
    global xp_reaction_timer_task
    if xp_reaction_timer_task and not xp_reaction_timer_task.done():
        xp_reaction_timer_task.cancel()
    await asyncio.sleep(minutes * 60)
    await disable_xp_reaction_timer()

async def schedule_event_disable(event_name, minutes):
    await asyncio.sleep(minutes * 60)
    await disable_event_timer(event_name)

async def restore_timers():
    global xp_reaction_timer_task, xp_reaction_enabled, xp_reaction_timer
    global event_timer_task, gift_timer_task, events_state
    if xp_reaction_timer.get("expires_at"):
        expires = datetime.fromisoformat(xp_reaction_timer["expires_at"])
        now = datetime.now()
        if now < expires:
            remaining = (expires - now).total_seconds() / 60
            xp_reaction_enabled = True
            xp_reaction_timer_task = asyncio.create_task(schedule_xp_reaction_disable(remaining))
            print(f"🔄 Restored XP Reaction timer: {remaining:.1f} minutes remaining")
        else:
            await disable_xp_reaction_timer()
    for event_name in ["event", "gift"]:
        if events_state[event_name].get("expires_at"):
            expires = datetime.fromisoformat(events_state[event_name]["expires_at"])
            now = datetime.now()
            if now < expires:
                remaining = (expires - now).total_seconds() / 60
                events_state[event_name]["enabled"] = True
                task = asyncio.create_task(schedule_event_disable(event_name, remaining))
                if event_name == "event":
                    event_timer_task = task
                else:
                    gift_timer_task = task
                print(f"🔄 Restored {event_name} timer: {remaining:.1f} minutes remaining")
            else:
                await disable_event_timer(event_name)

async def daily_reminder_loop():
    await bot.wait_until_ready()
    while True:
        try:
            tz_offset = xp_config.get("timezone_offset", 0)
            now = datetime.now() + timedelta(hours=tz_offset)
            today_str = now.strftime("%Y-%m-%d")
            sent_today = daily_reminder_config.get("last_sent_date") == today_str
            scheduled_minute = daily_reminder_config.get("scheduled_minute_today")
            if scheduled_minute is None or daily_reminder_config.get("scheduled_date") != today_str:
                scheduled_minute = random.randint(10 * 60, 20 * 60 - 1)
                daily_reminder_config["scheduled_minute_today"] = scheduled_minute
                daily_reminder_config["scheduled_date"] = today_str
                save_daily_reminder_config(daily_reminder_config)
            current_minute = now.hour * 60 + now.minute
            if not sent_today and current_minute >= scheduled_minute:
                channel = bot.get_channel(DAILY_REMINDER_CHANNEL_ID)
                if channel:
                    template = daily_reminder_config.get("message", DEFAULT_DAILY_REMINDER_MESSAGE)
                    msg = format_daily_reminder_message(template)
                    await channel.send(msg)
                    daily_reminder_config["last_sent_date"] = today_str
                    save_daily_reminder_config(daily_reminder_config)
                    print(f"⏰ Daily reminder sent for {today_str}")
            await asyncio.sleep(60)
        except asyncio.CancelledError:
            break
        except Exception as e:
            print(f"❌ Daily reminder error: {e}")
            await asyncio.sleep(60)

def is_command_enabled(command_name):
    return command_settings.get(command_name, True)

def is_chef_or_admin(user, member=None):
    if user.id == CHEF_ID:
        return True
    if member and hasattr(member, 'roles'):
        for role in member.roles:
            if role.id == ADMIN_ROLE_ID:
                return True
    return False

def is_chef_or_xp_manager(user, member=None):
    if user.id == CHEF_ID:
        return True
    if member and hasattr(member, 'roles'):
        for role in member.roles:
            if role.id == XP_MANAGER_ROLE_ID or role.id == XP_MANAGER_PLUS_ROLE_ID:
                return True
    return False

def is_chef_level(user, member=None):
    if user.id == CHEF_ID:
        return True
    if xp_manager_plus_settings.get("enabled", True):
        if member and hasattr(member, 'roles'):
            for role in member.roles:
                if role.id == XP_MANAGER_PLUS_ROLE_ID:
                    return True
    return False

def is_chef_only(user):
    return user.id == CHEF_ID

async def assign_member_role(member):
    try:
        role = member.guild.get_role(DAILY_REMINDER_ROLE_ID)
        if role and role not in member.roles:
            await member.add_roles(role)
    except Exception:
        pass

async def check_command_channel(interaction: discord.Interaction) -> bool:
    if command_channels and interaction.guild:
        author_member = interaction.guild.get_member(interaction.user.id)
        if not is_chef_or_xp_manager(interaction.user, author_member):
            if interaction.channel_id not in command_channels:
                mention = f"<#{command_channels[0]}>"
                await interaction.response.send_message(
                    f"{interaction.user.mention} Commands are only available in {mention}!",
                    ephemeral=True
                )
                return False
    return True

xp_data = load_xp()
invites_cache = {}
message_tracker = load_message_tracker()
inventory_data = load_inventory()
boosters_data = load_boosters()
inviter_tracker = load_inviter_tracker()
command_settings = load_command_settings()
daily_cooldowns = load_daily_cooldowns()
xp_reactions = load_xp_reactions()
xp_config = load_xp_config()
xp_reaction_channels = load_xp_channels()
xp_reaction_enabled = load_xp_reaction_enabled()
shop_items = load_shop_items()
events_state = load_events_state()
xp_reaction_timer = load_xp_reaction_timer()
daily_xp_tracker = load_daily_xp_tracker()
emoji_xp_cooldowns = {}
event_cooldowns = {}
gift_cooldowns = {}
xp_reaction_timer_task = None
event_timer_task = None
gift_timer_task = None
bot_start_time = None
xp_manager_plus_settings = {}
command_channels = []
daily_reminder_config = {}
daily_reminder_task = None

intents = discord.Intents.default()
intents.reactions = True
intents.message_content = True
intents.guilds = True
intents.members = True
intents.invites = True

bot = commands.Bot(command_prefix="!", intents=intents)


@tasks.loop(minutes=BACKUP_INTERVAL_MINUTES)
async def auto_backup():
    await backup_to_discord()

@auto_backup.before_loop
async def before_auto_backup():
    await bot.wait_until_ready()


async def load_invites(guild):
    try:
        invites = await guild.invites()
        invites_cache[guild.id] = {invite.code: invite.uses for invite in invites}
    except Exception:
        invites_cache[guild.id] = {}

async def check_missing_members():
    all_member_ids = set()
    for guild in bot.guilds:
        all_member_ids.update(member.id for member in guild.members)
    members_to_remove = []
    for member_id, inviter_id in inviter_tracker.items():
        if member_id not in all_member_ids:
            members_to_remove.append(member_id)
            if inviter_id in xp_data:
                xp_data[inviter_id] = max(0, xp_data.get(inviter_id, 0) - xp_config["xp_invitation"])
                print(f"🔻 Detected offline leave: Member ID {member_id} left. Removed {xp_config['xp_invitation']} XP from inviter (ID: {inviter_id}).")
    for member_id in members_to_remove:
        del inviter_tracker[member_id]
    if members_to_remove:
        save_xp(xp_data)
        save_inviter_tracker(inviter_tracker)
        print(f"✅ Processed {len(members_to_remove)} offline departures")


@bot.event
async def on_ready():
    global bot_start_time, xp_data, message_tracker, inventory_data, boosters_data
    global inviter_tracker, command_settings, daily_cooldowns, xp_reactions
    global xp_config, xp_reaction_channels, xp_reaction_enabled
    global shop_items, events_state, xp_reaction_timer, daily_xp_tracker
    global xp_manager_plus_settings, command_channels, daily_reminder_config, daily_reminder_task

    bot_start_time = datetime.now()
    print(f"✅ Logged in as {bot.user}")

    await restore_from_discord()

    xp_data = load_xp()
    message_tracker = load_message_tracker()
    inventory_data = load_inventory()
    boosters_data = load_boosters()
    inviter_tracker = load_inviter_tracker()
    command_settings = load_command_settings()
    daily_cooldowns = load_daily_cooldowns()
    xp_reactions = load_xp_reactions()
    xp_config = load_xp_config()
    xp_reaction_channels = load_xp_channels()
    xp_reaction_enabled = load_xp_reaction_enabled()
    shop_items = load_shop_items()
    events_state = load_events_state()
    xp_reaction_timer = load_xp_reaction_timer()
    daily_xp_tracker = load_daily_xp_tracker()
    xp_manager_plus_settings = load_xp_manager_plus_settings()
    command_channels = load_command_channels()
    daily_reminder_config = load_daily_reminder_config()
    print("📂 All data reloaded from backup")

    check_and_reset_daily_xp()
    await restore_timers()

    for guild in bot.guilds:
        await load_invites(guild)
    print(f"📊 Invites loaded for {len(bot.guilds)} server(s)")

    await check_missing_members()
    print(f"✅ Checked for members who left while bot was offline")

    if not auto_backup.is_running():
        auto_backup.start()
        print(f"🔄 Automatic backup started (every {BACKUP_INTERVAL_MINUTES} minutes)")

    if daily_reminder_task is None or daily_reminder_task.done():
        daily_reminder_task = asyncio.create_task(daily_reminder_loop())
        print("⏰ Daily reminder task started")

    try:
        synced = await bot.tree.sync()
        print(f"✅ Synced {len(synced)} slash command(s)")
    except Exception as e:
        print(f"❌ Slash command sync error: {e}")


@bot.event
async def on_member_join(member):
    if member.bot:
        return
    guild = member.guild
    try:
        new_invites = await guild.invites()
        old_invites = invites_cache.get(guild.id, {})
        for invite in new_invites:
            old_uses = old_invites.get(invite.code, 0)
            if invite.uses > old_uses:
                inviter = invite.inviter
                if inviter and not inviter.bot:
                    xp_to_add = xp_config["xp_invitation"]
                    can_add, actual_amount = can_add_xp(inviter.id, xp_to_add)
                    if can_add and actual_amount > 0:
                        xp_data[inviter.id] = xp_data.get(inviter.id, 0) + actual_amount
                        add_xp_to_tracker(inviter.id, actual_amount)
                        save_xp(xp_data)
                        inviter_tracker[member.id] = inviter.id
                        save_inviter_tracker(inviter_tracker)
                        try:
                            notification_channel = bot.get_channel(XP_NOTIFICATION_CHANNEL)
                            if notification_channel and hasattr(notification_channel, 'send'):
                                if actual_amount < xp_to_add:
                                    await notification_channel.send(
                                        f"🎉 Welcome {member.mention}! {inviter.mention} received {actual_amount} XP for inviting! (daily limit reached)"
                                    )
                                else:
                                    await notification_channel.send(
                                        f"🎉 Welcome {member.mention}! {inviter.mention} received {actual_amount} XP for inviting!"
                                    )
                        except Exception as e:
                            print(f"Error sending invite notification: {e}")
                break
        await load_invites(guild)
    except Exception as e:
        print(f"Invite tracking error: {e}")


@bot.event
async def on_member_remove(member):
    if member.bot:
        return
    if member.id in inviter_tracker:
        inviter_id = inviter_tracker[member.id]
        if inviter_id in xp_data:
            xp_data[inviter_id] = max(0, xp_data.get(inviter_id, 0) - xp_config["xp_invitation"])
            save_xp(xp_data)
            print(f"🔻 Member {member.name} left. Removed {xp_config['xp_invitation']} XP from inviter (ID: {inviter_id}).")
        del inviter_tracker[member.id]
        save_inviter_tracker(inviter_tracker)


@bot.event
async def on_member_update(before, after):
    if after.bot:
        return
    if before.premium_since is None and after.premium_since is not None:
        user_id = after.id
        if user_id in boosters_data:
            print(f"⚠️ {after.name} already received boost XP (skipping)")
            return
        boost_xp = xp_config.get("xp_boost", 500)
        can_add, actual_amount = can_add_xp(user_id, boost_xp)
        if can_add and actual_amount > 0:
            xp_data[user_id] = xp_data.get(user_id, 0) + actual_amount
            add_xp_to_tracker(user_id, actual_amount)
            save_xp(xp_data)
            boosters_data[user_id] = after.premium_since.isoformat()
            save_boosters(boosters_data)
            print(f"🚀 {after.name} boosted the server! Received {actual_amount} XP.")
            try:
                boost_channel = bot.get_channel(BOOST_NOTIFICATION_CHANNEL)
                if boost_channel and hasattr(boost_channel, 'send'):
                    if actual_amount < boost_xp:
                        await boost_channel.send(
                            f"🚀 **{after.mention} just boosted the server!** 🎉\n"
                            f"💎 Received **{actual_amount} XP** as a thank you! (daily limit reached) Total XP: **{xp_data[user_id]}**"
                        )
                    else:
                        await boost_channel.send(
                            f"🚀 **{after.mention} just boosted the server!** 🎉\n"
                            f"💎 Received **{actual_amount} XP** as a thank you! Total XP: **{xp_data[user_id]}**"
                        )
            except Exception as e:
                print(f"❌ Error sending boost notification: {e}")


@bot.event
async def on_message(message):
    if message.author.bot:
        await bot.process_commands(message)
        return
    if message.channel.id in XP_CHANNELS:
        user_id = message.author.id
        current_time = datetime.now()
        if user_id not in message_tracker:
            message_tracker[user_id] = {"messages": [], "xp_earned": 0}
        user_data = message_tracker[user_id]
        one_hour_ago = current_time - timedelta(hours=1)
        user_data["messages"] = [
            msg_time for msg_time in user_data["messages"]
            if datetime.fromisoformat(msg_time) > one_hour_ago
        ]
        current_hour_xp = len(user_data["messages"])
        if current_hour_xp < xp_config["max_xp_per_hour"]:
            xp_to_add = xp_config["xp_per_message"]
            can_add, actual_amount = can_add_xp(user_id, xp_to_add)
            if can_add and actual_amount > 0:
                user_data["messages"].append(current_time.isoformat())
                xp_data[user_id] = xp_data.get(user_id, 0) + actual_amount
                add_xp_to_tracker(user_id, actual_amount)
                save_xp(xp_data)
                save_message_tracker(message_tracker)
                if current_hour_xp + 1 == xp_config["max_xp_per_hour"]:
                    try:
                        notification_channel = bot.get_channel(XP_NOTIFICATION_CHANNEL)
                        if notification_channel and hasattr(notification_channel, 'send'):
                            await notification_channel.send(
                                f"🎉 {message.author.mention} has successfully collected {xp_config['max_xp_per_hour']} XP this hour! Total XP: {xp_data[user_id]}"
                            )
                    except Exception as e:
                        print(f"Error sending XP notification: {e}")
    await bot.process_commands(message)


@bot.event
async def on_raw_reaction_add(payload):
    if bot.user and payload.user_id == bot.user.id:
        return
    guild = bot.get_guild(payload.guild_id)
    if not guild:
        return
    member = guild.get_member(payload.user_id)
    if not member:
        try:
            member = await guild.fetch_member(payload.user_id)
        except Exception:
            return
    user = member
    emoji_match = False
    if payload.emoji.id:
        emoji_str = f"<:{payload.emoji.name}:{payload.emoji.id}>"
        emoji_match = emoji_str == EMOJI_DON
        print(f"🔍 Custom emoji detected: {emoji_str} | Expected: {EMOJI_DON} | Match: {emoji_match}")
    else:
        emoji_str = str(payload.emoji.name)
        emoji_match = emoji_str == EMOJI_DON
        print(f"🔍 Standard emoji detected: {emoji_str} | Expected: {EMOJI_DON} | Match: {emoji_match}")
    print(f"👤 User: {user.name} (ID: {user.id}) | Is chef/XP manager: {is_chef_or_xp_manager(user, member)}")
    if is_chef_or_xp_manager(user, member) and emoji_match:
        try:
            channel = bot.get_channel(payload.channel_id)
            if not channel:
                print("❌ Channel not found")
                return
            if not xp_reaction_enabled:
                print("❌ XP reactions are currently disabled")
                await channel.send(f"⚠️ XP reactions are currently disabled!")
                return
            if xp_reaction_channels and payload.channel_id not in xp_reaction_channels:
                print(f"❌ Channel {payload.channel_id} is not in the XP reaction whitelist")
                await channel.send(f"⚠️ XP reactions are not allowed in this channel!")
                return
            message = await channel.fetch_message(payload.message_id)
            target = message.author
            message_id = message.id
            print(f"🎯 Target: {target.name} (ID: {target.id}) | Is bot: {target.bot}")
            if target.bot:
                print("❌ Target is a bot, skipping XP reward")
                return
            if message_id in xp_reactions:
                print(f"⚠️ Message {message_id} already received XP reward, skipping")
                return
            current_time = datetime.now()
            cooldown_hours = xp_config.get("emoji_xp_cooldown_hours", 1)
            if target.id in emoji_xp_cooldowns:
                last_reward_time = datetime.fromisoformat(emoji_xp_cooldowns[target.id])
                time_since_last = current_time - last_reward_time
                if time_since_last < timedelta(hours=cooldown_hours):
                    remaining_time = timedelta(hours=cooldown_hours) - time_since_last
                    minutes = int(remaining_time.total_seconds() // 60)
                    print(f"⏰ {target.name} is on cooldown. {minutes} minutes remaining")
                    await channel.send(
                        f"⏰ {target.mention} must wait {minutes} more minutes before receiving XP via reaction!"
                    )
                    return
            xp_to_add = xp_config["emoji_xp_amount"]
            can_add, actual_amount = can_add_xp(target.id, xp_to_add)
            if can_add and actual_amount > 0:
                xp_data[target.id] = xp_data.get(target.id, 0) + actual_amount
                add_xp_to_tracker(target.id, actual_amount)
                xp_reactions[message_id] = {
                    "target_id": target.id,
                    "awarded_by": user.id,
                    "timestamp": current_time.isoformat(),
                    "amount": actual_amount
                }
                emoji_xp_cooldowns[target.id] = current_time.isoformat()
                save_xp(xp_data)
            save_xp_reactions(xp_reactions)
            total_xp = xp_data[target.id]
            print(f"✅ Gave {xp_config['emoji_xp_amount']} XP to {target.name}. New total: {total_xp}")
            await message.add_reaction("✅")
            await channel.send(
                f"💸 {target.mention} received {xp_config['emoji_xp_amount']} XP from **404ERROR**! Total XP: {total_xp}"
            )
        except Exception as e:
            print(f"❌ Error in on_raw_reaction_add: {e}")


@bot.event
async def on_raw_reaction_remove(payload):
    if bot.user and payload.user_id == bot.user.id:
        return
    guild = bot.get_guild(payload.guild_id)
    if not guild:
        return
    member = guild.get_member(payload.user_id)
    if not member:
        return
    user = member
    emoji_match = False
    if payload.emoji.id:
        emoji_str = f"<:{payload.emoji.name}:{payload.emoji.id}>"
        emoji_match = emoji_str == EMOJI_DON
    else:
        emoji_str = str(payload.emoji.name)
        emoji_match = emoji_str == EMOJI_DON
    if is_chef_or_xp_manager(user, member) and emoji_match:
        try:
            message_id = payload.message_id
            if message_id not in xp_reactions:
                print(f"⚠️ Message {message_id} has no XP reward to remove")
                return
            reaction_data = xp_reactions[message_id]
            target_id = reaction_data["target_id"]
            amount = reaction_data["amount"]
            xp_data[target_id] = max(0, xp_data.get(target_id, 0) - amount)
            del xp_reactions[message_id]
            save_xp(xp_data)
            save_xp_reactions(xp_reactions)
            target = await bot.fetch_user(target_id)
            total_xp = xp_data[target_id]
            print(f"🔻 Removed {amount} XP from {target.name}. New total: {total_xp}")
            if target_id in emoji_xp_cooldowns:
                del emoji_xp_cooldowns[target_id]
            channel = bot.get_channel(payload.channel_id)
            if channel:
                try:
                    message = await channel.fetch_message(payload.message_id)
                    await message.remove_reaction("✅", bot.user)
                except Exception:
                    pass
                await channel.send(
                    f"⚠️ {target.mention} lost {amount} XP (reaction removed by **404ERROR**). Total XP: {total_xp}"
                )
        except Exception as e:
            print(f"❌ Error in on_raw_reaction_remove: {e}")


# ─────────────────────────────────────────────
#  SLASH COMMANDS
# ─────────────────────────────────────────────

@bot.tree.command(name="xp", description="View your XP balance (or another member's if you're a manager)")
@app_commands.describe(member="The member whose XP you want to view (managers only)")
async def xp(interaction: discord.Interaction, member: Optional[discord.Member] = None):
    if not is_command_enabled('xp'):
        await interaction.response.send_message("❌ This command is currently disabled!", ephemeral=True)
        return
    if not await check_command_channel(interaction):
        return
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if member:
        if not is_chef_or_xp_manager(interaction.user, author_member):
            await interaction.response.send_message("❌ Only chef and XP managers can check others' XP!", ephemeral=True)
            return
        amount = xp_data.get(member.id, 0)
        await interaction.response.send_message(f"💰 {member.mention} has {amount} XP!")
    else:
        amount = xp_data.get(interaction.user.id, 0)
        await interaction.response.send_message(f"💰 You have {amount} XP!")
        if author_member:
            await assign_member_role(author_member)


@bot.tree.command(name="addxp", description="Add or remove XP from a member (Chef/XP-Manager+ only)")
@app_commands.describe(member="The member to modify", amount="XP to add (positive) or remove (negative)")
async def addxp(interaction: discord.Interaction, member: discord.Member, amount: int):
    if not is_command_enabled('addxp'):
        await interaction.response.send_message("❌ This command is currently disabled!", ephemeral=True)
        return
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can modify XP!", ephemeral=True)
        return
    if amount == 0:
        await interaction.response.send_message("❌ Amount cannot be 0!", ephemeral=True)
        return
    current_xp = xp_data.get(member.id, 0)
    if amount > 0:
        can_add, actual_amount = can_add_xp(member.id, amount)
        if not can_add or actual_amount == 0:
            daily_limit = xp_config.get("daily_xp_limit")
            current_daily = daily_xp_tracker["users"].get(member.id, 0)
            await interaction.response.send_message(
                f"⚠️ {member.mention} has reached the daily XP limit! ({current_daily}/{daily_limit} XP earned today)\n🔄 Limit resets at midnight.",
                ephemeral=True
            )
            return
        new_xp = current_xp + actual_amount
        xp_data[member.id] = new_xp
        add_xp_to_tracker(member.id, actual_amount)
        save_xp(xp_data)
        if actual_amount < amount:
            daily_limit = xp_config.get("daily_xp_limit")
            await interaction.response.send_message(f"⚠️ {member.mention} received {actual_amount} XP (limited to daily maximum of {daily_limit} XP)")
            await log_admin_action(interaction, f"XP ajouté à {member.mention}", f"+{actual_amount} XP (limité par le plafond journalier)\nNouveau total : {new_xp} XP")
        else:
            await interaction.response.send_message(f"✅ {member.mention} received {actual_amount} XP from 404ERROR!")
            await log_admin_action(interaction, f"XP ajouté à {member.mention}", f"+{actual_amount} XP\nNouveau total : {new_xp} XP")
    else:
        new_xp = max(0, current_xp + amount)
        xp_data[member.id] = new_xp
        save_xp(xp_data)
        await interaction.response.send_message(f"✅ {member.mention} lost {abs(amount)} XP (removed by 404ERROR)!")
        await log_admin_action(interaction, f"XP retiré à {member.mention}", f"-{abs(amount)} XP\nNouveau total : {new_xp} XP")


@bot.tree.command(name="setxp", description="Set a member's XP to an exact amount (Chef/XP-Manager+ only)")
@app_commands.describe(member="The member to set", amount="The exact XP amount to set")
async def setxp(interaction: discord.Interaction, member: discord.Member, amount: int):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can set XP!", ephemeral=True)
        return
    if amount < 0:
        await interaction.response.send_message("❌ XP amount cannot be negative!", ephemeral=True)
        return
    xp_data[member.id] = amount
    save_xp(xp_data)
    await interaction.response.send_message(f"✅ {member.mention} now has exactly {amount} XP!")
    await log_admin_action(interaction, f"XP défini pour {member.mention}", f"Nouveau total : {amount} XP")


@bot.tree.command(name="addxp_all", description="Add or remove XP for everyone (Chef/XP-Manager+ only)")
@app_commands.describe(amount="XP to add (positive) or remove (negative) from everyone")
async def addxp_all(interaction: discord.Interaction, amount: int):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can modify everyone's XP!", ephemeral=True)
        return
    if amount == 0:
        await interaction.response.send_message("❌ Amount cannot be 0!", ephemeral=True)
        return
    if not interaction.guild:
        await interaction.response.send_message("❌ This command can only be used in a server!", ephemeral=True)
        return
    view = ConfirmView(author_id=interaction.user.id)
    await interaction.response.send_message(
        f"⚠️ **WARNING!** You are about to {'add' if amount > 0 else 'remove'} **{abs(amount)} XP** to/from **EVERYONE**!\n"
        f"This will affect {len(xp_data)} users.\n"
        "Click **Confirm** to proceed or **Cancel** to abort. You have 30 seconds.",
        view=view,
        ephemeral=True
    )
    await view.wait()
    if view.value is True:
        modified_count = 0
        limited_count = 0
        for user_id in list(xp_data.keys()):
            current_xp = xp_data[user_id]
            if amount > 0:
                can_add, actual_amount = can_add_xp(user_id, amount)
                if can_add and actual_amount > 0:
                    xp_data[user_id] = current_xp + actual_amount
                    add_xp_to_tracker(user_id, actual_amount)
                    modified_count += 1
                    if actual_amount < amount:
                        limited_count += 1
                else:
                    limited_count += 1
            else:
                xp_data[user_id] = max(0, current_xp + amount)
                modified_count += 1
        save_xp(xp_data)
        action = f"added {amount}" if amount > 0 else f"removed {abs(amount)}"
        result_msg = f"✅ Successfully {action} XP to {modified_count} user(s)!"
        if limited_count > 0:
            result_msg += f"\n⚠️ {limited_count} user(s) reached their daily XP limit."
        await interaction.followup.send(result_msg, ephemeral=True)
        log_detail = f"{'Ajouté' if amount > 0 else 'Retiré'} : {abs(amount)} XP à {modified_count} utilisateur(s)"
        if limited_count > 0:
            log_detail += f"\n{limited_count} utilisateur(s) ont atteint leur limite journalière"
        await log_admin_action(interaction, f"XP {'ajouté à' if amount > 0 else 'retiré de'} tous les utilisateurs", log_detail)
    elif view.value is False:
        await interaction.followup.send("❌ Operation cancelled.", ephemeral=True)
    else:
        await interaction.followup.send("⏱️ Time expired. Operation cancelled.", ephemeral=True)


@bot.tree.command(name="addxp_multi", description="Add or remove XP from multiple members (Chef/XP-Manager+ only)")
@app_commands.describe(members="Mention the members separated by spaces (e.g. @user1 @user2)", amount="XP to add (positive) or remove (negative)")
async def addxp_multi(interaction: discord.Interaction, members: str, amount: int):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can modify XP!", ephemeral=True)
        return
    if amount == 0:
        await interaction.response.send_message("❌ Amount cannot be 0!", ephemeral=True)
        return
    member_ids = [int(m) for m in re.findall(r'<@!?(\d+)>', members)]
    if not member_ids:
        await interaction.response.send_message("❌ You must mention at least one member!\nExample: `/addxp_multi members:@user1 @user2 amount:50`", ephemeral=True)
        return
    guild_members = []
    for mid in member_ids:
        m = interaction.guild.get_member(mid) if interaction.guild else None
        if m:
            guild_members.append(m)
    if not guild_members:
        await interaction.response.send_message("❌ No valid members found in the mentions!", ephemeral=True)
        return
    results = []
    for member in guild_members:
        current_xp = xp_data.get(member.id, 0)
        if amount > 0:
            can_add, actual_amount = can_add_xp(member.id, amount)
            if can_add and actual_amount > 0:
                xp_data[member.id] = current_xp + actual_amount
                add_xp_to_tracker(member.id, actual_amount)
                if actual_amount < amount:
                    daily_limit = xp_config.get("daily_xp_limit")
                    results.append(f"⚠️ {member.mention}: +{actual_amount} XP (daily limit: {daily_limit})")
                else:
                    results.append(f"✅ {member.mention}: +{actual_amount} XP")
            else:
                daily_limit = xp_config.get("daily_xp_limit")
                current_daily = daily_xp_tracker["users"].get(member.id, 0)
                results.append(f"❌ {member.mention}: daily limit reached ({current_daily}/{daily_limit})")
        else:
            xp_data[member.id] = max(0, current_xp + amount)
            results.append(f"✅ {member.mention}: {amount} XP")
    save_xp(xp_data)
    result_text = "\n".join(results)
    action = "added" if amount > 0 else "removed"
    await interaction.response.send_message(f"**XP {action} for {len(guild_members)} member(s):**\n{result_text}")
    members_list = ", ".join([m.display_name for m in guild_members])
    await log_admin_action(interaction, f"XP {'ajouté à' if amount > 0 else 'retiré de'} plusieurs utilisateurs", f"Montant : {abs(amount)} XP | Utilisateurs : {members_list}")


@bot.tree.command(name="setxp_limit", description="View or set the daily XP limit (Chef/XP-Manager+ only)")
@app_commands.describe(limit="A positive number to set the limit, 'remove' to remove it, or leave empty to view current")
async def setxp_limit(interaction: discord.Interaction, limit: Optional[str] = None):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can set daily XP limit!", ephemeral=True)
        return
    if limit is None:
        current_limit = xp_config.get("daily_xp_limit")
        if current_limit is None:
            await interaction.response.send_message(
                "ℹ️ No daily XP limit is currently set. Use `/setxp_limit limit:<number>` to set one.\n💡 This limit resets every day at midnight (based on your configured timezone).",
                ephemeral=True
            )
        else:
            await interaction.response.send_message(
                f"ℹ️ Current daily XP limit: **{current_limit}** XP per day\nUse `/setxp_limit limit:remove` to remove the limit.",
                ephemeral=True
            )
        return
    if limit.lower() == "remove":
        xp_config["daily_xp_limit"] = None
        save_xp_config(xp_config)
        await interaction.response.send_message("✅ Daily XP limit removed! Users can now earn unlimited XP per day.", ephemeral=True)
        await log_admin_action(interaction, "Limite XP journalier supprimée")
        return
    try:
        limit_val = int(limit)
        if limit_val < 0:
            await interaction.response.send_message("❌ Daily XP limit cannot be negative!", ephemeral=True)
            return
        xp_config["daily_xp_limit"] = limit_val
        save_xp_config(xp_config)
        tz = xp_config.get('timezone_offset', 0)
        sign = '+' if tz >= 0 else ''
        await interaction.response.send_message(
            f"✅ Daily XP limit set to **{limit_val}** XP per day! Each user can earn up to this amount daily.\n🔄 Limit resets at midnight (UTC{sign}{tz}).",
            ephemeral=True
        )
        await log_admin_action(interaction, f"Limite XP journalier définie à {limit_val} XP")
    except ValueError:
        await interaction.response.send_message("❌ Invalid value! Enter a positive number or 'remove'.", ephemeral=True)


@bot.tree.command(name="resetdailyxp", description="Reset the daily XP tracker for a member or everyone (Chef/XP-Manager+ only)")
@app_commands.describe(member="The member to reset (leave empty to reset everyone)")
async def resetdailyxp(interaction: discord.Interaction, member: Optional[discord.Member] = None):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can reset daily XP!", ephemeral=True)
        return
    global daily_xp_tracker
    if member:
        if member.id in daily_xp_tracker["users"]:
            old_amount = daily_xp_tracker["users"].pop(member.id)
            save_daily_xp_tracker(daily_xp_tracker)
            await interaction.response.send_message(f"✅ Daily XP reset for {member.mention}! (was {old_amount} XP today)", ephemeral=True)
            await log_admin_action(interaction, f"Réinitialisation XP journalier pour {member.mention}", f"Montant effacé : {old_amount} XP")
        else:
            await interaction.response.send_message(f"ℹ️ {member.mention} has no daily XP recorded today.", ephemeral=True)
    else:
        user_count = len(daily_xp_tracker["users"])
        daily_xp_tracker = {"date": get_current_date(), "users": {}}
        save_daily_xp_tracker(daily_xp_tracker)
        await interaction.response.send_message(f"✅ Daily XP tracker reset for all users! ({user_count} user(s) affected)", ephemeral=True)
        await log_admin_action(interaction, "Réinitialisation XP journalier pour tous les utilisateurs", f"{user_count} utilisateur(s) affecté(s)")


@bot.tree.command(name="utc", description="View or set the bot timezone (Chef/XP-Manager+ only)")
@app_commands.describe(offset="Timezone offset, e.g. +2 or -5. Leave empty to view current.")
async def utc(interaction: discord.Interaction, offset: Optional[str] = None):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can set the timezone!", ephemeral=True)
        return
    if offset is None:
        current_offset = xp_config.get("timezone_offset", 0)
        sign = "+" if current_offset >= 0 else ""
        await interaction.response.send_message(
            f"ℹ️ Current timezone: **UTC{sign}{current_offset}**\nUse `/utc offset:+2` or `/utc offset:-5` to change it.",
            ephemeral=True
        )
        return
    try:
        offset_value = int(offset)
        if offset_value < -12 or offset_value > 14:
            await interaction.response.send_message("❌ Timezone offset must be between -12 and +14!", ephemeral=True)
            return
        xp_config["timezone_offset"] = offset_value
        save_xp_config(xp_config)
        sign = "+" if offset_value >= 0 else ""
        await interaction.response.send_message(f"✅ Timezone set to **UTC{sign}{offset_value}**!", ephemeral=True)
        await log_admin_action(interaction, f"Fuseau horaire modifié → UTC{sign}{offset_value}")
    except ValueError:
        await interaction.response.send_message("❌ Invalid format! Use: `/utc offset:+2` or `/utc offset:-5`", ephemeral=True)


@bot.tree.command(name="resetxp_all", description="⚠️ Reset ALL XP for everyone (Chef only)")
async def resetxp_all(interaction: discord.Interaction):
    if not is_chef_only(interaction.user):
        await interaction.response.send_message("❌ Only the chef can reset all XP!", ephemeral=True)
        return
    view = ConfirmView(author_id=interaction.user.id)
    await interaction.response.send_message(
        "⚠️ **WARNING!** You are about to **RESET ALL XP** for everyone!\n"
        "This action is **IRREVERSIBLE**!\n"
        "Click **Confirm** to proceed or **Cancel** to abort. You have 30 seconds.",
        view=view,
        ephemeral=True
    )
    await view.wait()
    if view.value is True:
        user_count = len(xp_data)
        xp_data.clear()
        save_xp(xp_data)
        await interaction.followup.send("🔄 All XP have been reset! Everyone starts from 0.", ephemeral=True)
        await log_admin_action(interaction, "⚠️ RESET TOTAL DES XP", f"XP de {user_count} utilisateur(s) remis à 0")
    elif view.value is False:
        await interaction.followup.send("❌ Reset cancelled. XP preserved.", ephemeral=True)
    else:
        await interaction.followup.send("⏱️ Time expired. Reset cancelled.", ephemeral=True)


@bot.tree.command(name="resetxp", description="Reset a specific member's XP to 0 (Chef/XP-Manager+ only)")
@app_commands.describe(member="The member whose XP to reset")
async def resetxp(interaction: discord.Interaction, member: discord.Member):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP+ can reset a member's XP!", ephemeral=True)
        return
    old_xp = xp_data.get(member.id, 0)
    xp_data[member.id] = 0
    save_xp(xp_data)
    await interaction.response.send_message(f"🔄 {member.mention}'s XP has been reset to **0** (was {old_xp} XP).", ephemeral=True)
    await log_admin_action(interaction, f"XP de {member.display_name} remis à 0", f"XP précédent : {old_xp}")


@bot.tree.command(name="backup", description="Trigger a manual backup to Discord (Chef/XP-Manager+ only)")
async def backup(interaction: discord.Interaction):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can trigger manual backups!", ephemeral=True)
        return
    await interaction.response.send_message("💾 Starting manual backup to Discord...", ephemeral=True)
    try:
        await backup_to_discord()
        await interaction.followup.send("✅ **Manual backup completed!** All data has been saved to Discord.\n🔄 You can safely restart the bot now.", ephemeral=True)
        await log_admin_action(interaction, "Backup manuel déclenché", "Toutes les données ont été sauvegardées sur Discord")
    except Exception as e:
        await interaction.followup.send(f"❌ Backup failed: {e}\nPlease check the console logs.", ephemeral=True)
        print(f"❌ Manual backup error: {e}")


@bot.tree.command(name="shop", description="View the XP shop")
async def shop(interaction: discord.Interaction):
    if not is_command_enabled('shop'):
        await interaction.response.send_message("❌ This command is currently disabled!", ephemeral=True)
        return
    if not await check_command_channel(interaction):
        return
    if not shop_items:
        await interaction.response.send_message("🛒 **404ERROR's Shop**\n\n⚠️ The shop is empty! The chef can add items with `/addshopitem`")
        return
    shop_text = "🛒 **404ERROR's Shop**\n\n"
    for item_id in sorted(shop_items.keys(), key=lambda x: int(x)):
        item = shop_items[item_id]
        shop_text += f"{item_id}️⃣ **{item['name']}** - {item['price']} XP (use `/buy item:{item_id}`)\n"
    await interaction.response.send_message(shop_text)


@bot.tree.command(name="buy", description="Buy an item from the shop")
@app_commands.describe(item="The item number to buy (use /shop to see the list)")
async def buy(interaction: discord.Interaction, item: str):
    if not is_command_enabled('buy'):
        await interaction.response.send_message("❌ This command is currently disabled!", ephemeral=True)
        return
    if not await check_command_channel(interaction):
        return
    user_id = interaction.user.id
    user_xp = xp_data.get(user_id, 0)
    if item not in shop_items:
        await interaction.response.send_message("❌ Invalid item number! Use `/shop` to see items.", ephemeral=True)
        return
    cost = shop_items[item]["price"]
    name = shop_items[item]["name"]
    if user_xp < cost:
        await interaction.response.send_message(f"❌ You don't have enough XP to buy **{name}**!", ephemeral=True)
        return
    xp_data[user_id] -= cost
    save_xp(xp_data)
    if user_id not in inventory_data:
        inventory_data[user_id] = []
    inventory_data[user_id].append(name)
    save_inventory(inventory_data)
    await interaction.response.send_message(f"✅ {interaction.user.mention} successfully bought **{name}** for {cost} XP! Remaining XP: {xp_data[user_id]}")


@bot.tree.command(name="addshopitem", description="Add a new item to the shop (Chef/XP-Manager+ only)")
@app_commands.describe(item_id="Item number (e.g. 3)", price="Price in XP", name="Item name with emoji (e.g. 💀 Death Item)")
async def addshopitem(interaction: discord.Interaction, item_id: str, price: int, name: str):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can add shop items!", ephemeral=True)
        return
    if price <= 0:
        await interaction.response.send_message("❌ Price must be a positive number!", ephemeral=True)
        return
    global shop_items
    if item_id in shop_items:
        view = ConfirmView(author_id=interaction.user.id)
        await interaction.response.send_message(
            f"⚠️ Item #{item_id} already exists: **{shop_items[item_id]['name']}** ({shop_items[item_id]['price']} XP)\nThis will overwrite it. Click **Confirm** to proceed.",
            view=view,
            ephemeral=True
        )
        await view.wait()
        if view.value is not True:
            await interaction.followup.send("❌ Cancelled. Item not modified.", ephemeral=True)
            return
        shop_items[item_id] = {"name": name, "price": price}
        save_shop_items(shop_items)
        await interaction.followup.send(f"✅ Successfully updated item #{item_id}: **{name}** for {price} XP!", ephemeral=True)
        await log_admin_action(interaction, f"Item mis à jour dans le shop : #{item_id}", f"Nom : {name}\nPrix : {price} XP")
    else:
        shop_items[item_id] = {"name": name, "price": price}
        save_shop_items(shop_items)
        await interaction.response.send_message(f"✅ Successfully added item #{item_id}: **{name}** for {price} XP!\nUsers can buy it with `/buy item:{item_id}`")
        await log_admin_action(interaction, f"Item ajouté au shop : #{item_id}", f"Nom : {name}\nPrix : {price} XP")


@bot.tree.command(name="removeshopitem", description="Remove an item from the shop (Chef/XP-Manager+ only)")
@app_commands.describe(item_id="The item number to remove")
async def removeshopitem(interaction: discord.Interaction, item_id: str):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can remove shop items!", ephemeral=True)
        return
    global shop_items
    if item_id not in shop_items:
        await interaction.response.send_message(f"❌ Item #{item_id} doesn't exist in the shop! Use `/shop` to see available items.", ephemeral=True)
        return
    item_name = shop_items[item_id]['name']
    item_price = shop_items[item_id]['price']
    view = ConfirmView(author_id=interaction.user.id)
    await interaction.response.send_message(
        f"⚠️ You are about to **REMOVE** item #{item_id}: **{item_name}** ({item_price} XP)\nClick **Confirm** to proceed or **Cancel** to abort. You have 30 seconds.",
        view=view,
        ephemeral=True
    )
    await view.wait()
    if view.value is True:
        del shop_items[item_id]
        save_shop_items(shop_items)
        await interaction.followup.send(f"🗑️ Successfully removed item #{item_id}: **{item_name}** from the shop!", ephemeral=True)
        await log_admin_action(interaction, f"Item retiré du shop : #{item_id}", f"Nom : {item_name}\nPrix : {item_price} XP")
    elif view.value is False:
        await interaction.followup.send("❌ Cancelled. Item not removed.", ephemeral=True)
    else:
        await interaction.followup.send("⏱️ Time expired. Cancelled.", ephemeral=True)


@bot.tree.command(name="event", description="Claim event XP or manage the event (admin)")
@app_commands.describe(action="Leave empty to claim. Admins: use 'enable', 'disable', or a number of minutes.")
async def event(interaction: discord.Interaction, action: Optional[str] = None):
    global events_state, event_timer_task, event_cooldowns
    if action:
        author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
        if not is_chef_level(interaction.user, author_member):
            await interaction.response.send_message("❌ Only the chef and XP-Manager+ can activate/deactivate events!", ephemeral=True)
            return
    if action is None:
        if not await check_command_channel(interaction):
            return
        if not events_state["event"]["enabled"]:
            await interaction.response.send_message("❌ The event is not currently active!", ephemeral=True)
            return
        user_id = interaction.user.id
        if user_id in event_cooldowns:
            last_claim = datetime.fromisoformat(event_cooldowns[user_id])
            cooldown_hours = events_state["event"]["cooldown_hours"]
            time_since = datetime.now() - last_claim
            if time_since < timedelta(hours=cooldown_hours):
                remaining = timedelta(hours=cooldown_hours) - time_since
                hours = int(remaining.total_seconds() // 3600)
                minutes = int((remaining.total_seconds() % 3600) // 60)
                await interaction.response.send_message(f"⏰ You already claimed the event! Wait {hours}h {minutes}m before claiming again.", ephemeral=True)
                return
        xp_reward = events_state["event"]["xp_reward"]
        can_add, actual_amount = can_add_xp(user_id, xp_reward)
        if can_add and actual_amount > 0:
            xp_data[user_id] = xp_data.get(user_id, 0) + actual_amount
            add_xp_to_tracker(user_id, actual_amount)
            save_xp(xp_data)
            event_cooldowns[user_id] = datetime.now().isoformat()
            if actual_amount < xp_reward:
                await interaction.response.send_message(f"🎉 {interaction.user.mention} claimed the event and received {actual_amount} XP! (daily limit reached) Total XP: {xp_data[user_id]}")
            else:
                await interaction.response.send_message(f"🎉 {interaction.user.mention} claimed the event and received {actual_amount} XP! Total XP: {xp_data[user_id]}")
            if interaction.guild:
                m = interaction.guild.get_member(interaction.user.id)
                if m:
                    await assign_member_role(m)
        else:
            daily_limit = xp_config.get("daily_xp_limit")
            current_daily = daily_xp_tracker["users"].get(user_id, 0)
            await interaction.response.send_message(f"⚠️ You have reached your daily XP limit! ({current_daily}/{daily_limit} XP earned today)\n🔄 Limit resets at midnight.", ephemeral=True)
        return
    if action.lower() == 'enable':
        events_state["event"]["enabled"] = True
        events_state["event"]["expires_at"] = None
        if event_timer_task and not event_timer_task.done():
            event_timer_task.cancel()
        save_events_state(events_state)
        await interaction.response.send_message(f"✅ Event **enabled** permanently! Users can claim {events_state['event']['xp_reward']} XP with `/event`", ephemeral=True)
        await log_admin_action(interaction, "Event activé (permanent)", f"Récompense : {events_state['event']['xp_reward']} XP")
    elif action.lower() == 'disable':
        events_state["event"]["enabled"] = False
        events_state["event"]["expires_at"] = None
        if event_timer_task and not event_timer_task.done():
            event_timer_task.cancel()
        save_events_state(events_state)
        await interaction.response.send_message("❌ Event **disabled**!", ephemeral=True)
        await log_admin_action(interaction, "Event désactivé")
    else:
        try:
            minutes = int(action)
            if minutes <= 0:
                await interaction.response.send_message("❌ Minutes must be a positive number!", ephemeral=True)
                return
            events_state["event"]["enabled"] = True
            expires_at = datetime.now() + timedelta(minutes=minutes)
            events_state["event"]["expires_at"] = expires_at.isoformat()
            save_events_state(events_state)
            event_timer_task = asyncio.create_task(schedule_event_disable("event", minutes))
            await interaction.response.send_message(
                f"✅ Event **enabled for {minutes} minutes**! Users can claim {events_state['event']['xp_reward']} XP with `/event`. Auto-disables at {expires_at.strftime('%H:%M:%S')}.",
                ephemeral=True
            )
            await log_admin_action(interaction, f"Event activé ({minutes} minutes)", f"Récompense : {events_state['event']['xp_reward']} XP | Fin : {expires_at.strftime('%H:%M:%S')}")
        except ValueError:
            await interaction.response.send_message("❌ Invalid action! Use `enable`, `disable`, or a number of minutes (e.g., `action:5`).", ephemeral=True)


@bot.tree.command(name="gift", description="Claim gift XP or manage gifts (admin)")
@app_commands.describe(action="Leave empty to claim. Admins: use 'enable', 'disable', or a number of minutes.")
async def gift(interaction: discord.Interaction, action: Optional[str] = None):
    global events_state, gift_timer_task, gift_cooldowns
    if action:
        author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
        if not is_chef_level(interaction.user, author_member):
            await interaction.response.send_message("❌ Only the chef and XP-Manager+ can activate/deactivate gifts!", ephemeral=True)
            return
    if action is None:
        if not await check_command_channel(interaction):
            return
        if not events_state["gift"]["enabled"]:
            await interaction.response.send_message("❌ Gifts are not currently available!", ephemeral=True)
            return
        user_id = interaction.user.id
        if user_id in gift_cooldowns:
            last_claim = datetime.fromisoformat(gift_cooldowns[user_id])
            cooldown_hours = events_state["gift"]["cooldown_hours"]
            time_since = datetime.now() - last_claim
            if time_since < timedelta(hours=cooldown_hours):
                remaining = timedelta(hours=cooldown_hours) - time_since
                hours = int(remaining.total_seconds() // 3600)
                minutes = int((remaining.total_seconds() % 3600) // 60)
                await interaction.response.send_message(f"⏰ You already claimed a gift! Wait {hours}h {minutes}m before claiming again.", ephemeral=True)
                return
        xp_reward = events_state["gift"]["xp_reward"]
        can_add, actual_amount = can_add_xp(user_id, xp_reward)
        if can_add and actual_amount > 0:
            xp_data[user_id] = xp_data.get(user_id, 0) + actual_amount
            add_xp_to_tracker(user_id, actual_amount)
            save_xp(xp_data)
            gift_cooldowns[user_id] = datetime.now().isoformat()
            if actual_amount < xp_reward:
                await interaction.response.send_message(f"🎁 {interaction.user.mention} claimed a gift and received {actual_amount} XP! (daily limit reached) Total XP: {xp_data[user_id]}")
            else:
                await interaction.response.send_message(f"🎁 {interaction.user.mention} claimed a gift and received {actual_amount} XP! Total XP: {xp_data[user_id]}")
            if interaction.guild:
                m = interaction.guild.get_member(interaction.user.id)
                if m:
                    await assign_member_role(m)
        else:
            daily_limit = xp_config.get("daily_xp_limit")
            current_daily = daily_xp_tracker["users"].get(user_id, 0)
            await interaction.response.send_message(f"⚠️ You have reached your daily XP limit! ({current_daily}/{daily_limit} XP earned today)\n🔄 Limit resets at midnight.", ephemeral=True)
        return
    if action.lower() == 'enable':
        events_state["gift"]["enabled"] = True
        events_state["gift"]["expires_at"] = None
        if gift_timer_task and not gift_timer_task.done():
            gift_timer_task.cancel()
        save_events_state(events_state)
        await interaction.response.send_message(f"✅ Gifts **enabled** permanently! Users can claim {events_state['gift']['xp_reward']} XP with `/gift`", ephemeral=True)
        await log_admin_action(interaction, "Gift activé (permanent)", f"Récompense : {events_state['gift']['xp_reward']} XP")
    elif action.lower() == 'disable':
        events_state["gift"]["enabled"] = False
        events_state["gift"]["expires_at"] = None
        if gift_timer_task and not gift_timer_task.done():
            gift_timer_task.cancel()
        save_events_state(events_state)
        await interaction.response.send_message("❌ Gifts **disabled**!", ephemeral=True)
        await log_admin_action(interaction, "Gift désactivé")
    else:
        try:
            minutes = int(action)
            if minutes <= 0:
                await interaction.response.send_message("❌ Minutes must be a positive number!", ephemeral=True)
                return
            events_state["gift"]["enabled"] = True
            expires_at = datetime.now() + timedelta(minutes=minutes)
            events_state["gift"]["expires_at"] = expires_at.isoformat()
            save_events_state(events_state)
            gift_timer_task = asyncio.create_task(schedule_event_disable("gift", minutes))
            await interaction.response.send_message(
                f"✅ Gifts **enabled for {minutes} minutes**! Users can claim {events_state['gift']['xp_reward']} XP with `/gift`. Auto-disables at {expires_at.strftime('%H:%M:%S')}.",
                ephemeral=True
            )
            await log_admin_action(interaction, f"Gift activé ({minutes} minutes)", f"Récompense : {events_state['gift']['xp_reward']} XP | Fin : {expires_at.strftime('%H:%M:%S')}")
        except ValueError:
            await interaction.response.send_message("❌ Invalid action! Use `enable`, `disable`, or a number of minutes (e.g., `action:5`).", ephemeral=True)


@bot.tree.command(name="topxp", description="View the top 10 XP leaderboard")
async def topxp(interaction: discord.Interaction):
    if not is_command_enabled('topxp'):
        await interaction.response.send_message("❌ This command is currently disabled!", ephemeral=True)
        return
    if not await check_command_channel(interaction):
        return
    if not xp_data:
        await interaction.response.send_message("❌ No one has XP yet!")
        return
    await interaction.response.defer()
    sorted_users = sorted(xp_data.items(), key=lambda x: x[1], reverse=True)[:10]
    message = "🏆 **XP Leaderboard** 🏆\n\n"
    for i, (user_id, xp) in enumerate(sorted_users, 1):
        try:
            user = await bot.fetch_user(user_id)
            message += f"{i}. {user.name}: {xp} XP\n"
        except Exception:
            message += f"{i}. Unknown User: {xp} XP\n"
    await interaction.followup.send(message)


@bot.tree.command(name="top", description="View the top N XP leaderboard (Chef/XP-Manager+ only)")
@app_commands.describe(limit="Number of users to show (max 100, default 10)")
async def top(interaction: discord.Interaction, limit: int = 10):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can use custom top rankings!", ephemeral=True)
        return
    if not is_command_enabled('topxp'):
        await interaction.response.send_message("❌ This command is currently disabled!", ephemeral=True)
        return
    if not xp_data:
        await interaction.response.send_message("❌ No one has XP yet!", ephemeral=True)
        return
    if limit <= 0:
        await interaction.response.send_message("❌ Limit must be a positive number!", ephemeral=True)
        return
    if limit > 100:
        await interaction.response.send_message("❌ Maximum limit is 100 users!", ephemeral=True)
        return
    await interaction.response.defer()
    sorted_users = sorted(xp_data.items(), key=lambda x: x[1], reverse=True)[:limit]
    message = f"🏆 **Top {limit} XP Leaderboard** 🏆\n\n"
    for i, (user_id, xp) in enumerate(sorted_users, 1):
        try:
            user = await bot.fetch_user(user_id)
            message += f"{i}. {user.name}: {xp} XP\n"
        except Exception:
            message += f"{i}. Unknown User: {xp} XP\n"
    await interaction.followup.send(message)


@bot.tree.command(name="inventory", description="View your inventory (or another member's for admins)")
@app_commands.describe(member="The member whose inventory to view (Chef/XP-Manager+ only)")
async def inventory(interaction: discord.Interaction, member: Optional[discord.Member] = None):
    if not is_command_enabled('inventory'):
        await interaction.response.send_message("❌ This command is currently disabled!", ephemeral=True)
        return
    if not await check_command_channel(interaction):
        return
    target = member if member else interaction.user
    user_id = target.id
    if member:
        author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
        if not is_chef_level(interaction.user, author_member):
            await interaction.response.send_message("❌ Only chef and XP-Manager+ can check others' inventory!", ephemeral=True)
            return
    items = inventory_data.get(user_id, [])
    if not items:
        await interaction.response.send_message(f"🎒 {target.mention}'s inventory is empty!")
        return
    from collections import Counter
    item_counts = Counter(items)
    message = f"🎒 **{target.display_name}'s Inventory:**\n\n"
    for item, count in item_counts.items():
        message += f"• {item} x{count}\n"
    await interaction.response.send_message(message)


@bot.tree.command(name="resetinventory", description="Reset a member's inventory (Chef/XP-Manager+ only)")
@app_commands.describe(member="The member whose inventory to reset")
async def resetinventory(interaction: discord.Interaction, member: discord.Member):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can reset inventories!", ephemeral=True)
        return
    user_id = member.id
    if user_id in inventory_data:
        inventory_data[user_id] = []
        save_inventory(inventory_data)
        await interaction.response.send_message(f"✅ {member.mention}'s inventory has been reset!", ephemeral=True)
        await log_admin_action(interaction, f"Inventaire réinitialisé pour {member.mention}")
    else:
        await interaction.response.send_message(f"❌ {member.mention} has no inventory to reset!", ephemeral=True)


@bot.tree.command(name="additem", description="Add an item directly to a member's inventory (Chef/XP-Manager+ only)")
@app_commands.describe(member="The member to give the item to", item_name="Name of the item to add")
async def additem(interaction: discord.Interaction, member: discord.Member, item_name: str):
    if not is_command_enabled('additem'):
        await interaction.response.send_message("❌ This command is currently disabled!", ephemeral=True)
        return
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can add items!", ephemeral=True)
        return
    user_id = member.id
    if user_id not in inventory_data:
        inventory_data[user_id] = []
    inventory_data[user_id].append(item_name)
    save_inventory(inventory_data)
    await interaction.response.send_message(f"✅ Added **{item_name}** to {member.mention}'s inventory!", ephemeral=True)
    await log_admin_action(interaction, f"Item ajouté à {member.mention}", f"Item : {item_name}")


@bot.tree.command(name="removeitem", description="Remove an item from a member's inventory (Chef/XP-Manager+ only)")
@app_commands.describe(member="The member to remove the item from", item_name="Name of the item to remove")
async def removeitem(interaction: discord.Interaction, member: discord.Member, item_name: str):
    if not is_command_enabled('removeitem'):
        await interaction.response.send_message("❌ This command is currently disabled!", ephemeral=True)
        return
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can remove items!", ephemeral=True)
        return
    user_id = member.id
    if user_id not in inventory_data or not inventory_data[user_id]:
        await interaction.response.send_message(f"❌ {member.mention} has no items in inventory!", ephemeral=True)
        return
    if item_name in inventory_data[user_id]:
        inventory_data[user_id].remove(item_name)
        save_inventory(inventory_data)
        await interaction.response.send_message(f"✅ Removed **{item_name}** from {member.mention}'s inventory!", ephemeral=True)
        await log_admin_action(interaction, f"Item retiré de {member.mention}", f"Item : {item_name}")
    else:
        await interaction.response.send_message(f"❌ {member.mention} doesn't have **{item_name}** in their inventory!", ephemeral=True)


@bot.tree.command(name="daily", description="Claim your daily XP reward")
async def daily(interaction: discord.Interaction):
    if not is_command_enabled('daily'):
        await interaction.response.send_message("❌ This command is currently disabled!", ephemeral=True)
        return
    if not await check_command_channel(interaction):
        return
    user_id = interaction.user.id
    current_time = datetime.now()
    if user_id in daily_cooldowns:
        last_claim = datetime.fromisoformat(daily_cooldowns[user_id])
        time_diff = current_time - last_claim
        if time_diff < timedelta(hours=24):
            remaining_time = timedelta(hours=24) - time_diff
            hours = int(remaining_time.total_seconds() // 3600)
            minutes = int((remaining_time.total_seconds() % 3600) // 60)
            await interaction.response.send_message(f"⏰ You already claimed your daily XP! Come back in {hours}h {minutes}m", ephemeral=True)
            return
    xp_to_add = xp_config["daily_xp_reward"]
    can_add, actual_amount = can_add_xp(user_id, xp_to_add)
    if can_add and actual_amount > 0:
        xp_data[user_id] = xp_data.get(user_id, 0) + actual_amount
        add_xp_to_tracker(user_id, actual_amount)
        daily_cooldowns[user_id] = current_time.isoformat()
        save_xp(xp_data)
        save_daily_cooldowns(daily_cooldowns)
        if actual_amount < xp_to_add:
            await interaction.response.send_message(f"🎁 {interaction.user.mention} claimed their daily reward! +{actual_amount} XP! (daily limit reached) Total XP: {xp_data[user_id]}")
        else:
            await interaction.response.send_message(f"🎁 {interaction.user.mention} claimed their daily reward! +{actual_amount} XP! Total XP: {xp_data[user_id]}")
        if interaction.guild:
            m = interaction.guild.get_member(interaction.user.id)
            if m:
                await assign_member_role(m)
    else:
        daily_limit = xp_config.get("daily_xp_limit")
        current_daily = daily_xp_tracker["users"].get(user_id, 0)
        await interaction.response.send_message(f"⚠️ You have reached your daily XP limit! ({current_daily}/{daily_limit} XP earned today)\n🔄 Limit resets at midnight.", ephemeral=True)


@bot.tree.command(name="setxpsettings", description="View or change XP configuration values (Chef/XP-Manager+ only)")
@app_commands.describe(
    setting="The setting to change (leave empty to see all settings)",
    value="The new value for the setting"
)
async def setxpsettings(interaction: discord.Interaction, setting: Optional[str] = None, value: Optional[int] = None):
    global events_state
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can modify XP settings!", ephemeral=True)
        return
    if setting is None or value is None:
        settings_info = (
            "⚙️ **XP Configuration Settings:**\n\n"
            f"📝 `xp_per_message`: {xp_config['xp_per_message']} XP per message\n"
            f"⏰ `max_xp_per_hour`: {xp_config['max_xp_per_hour']} XP max per hour\n"
            f"🎁 `daily_xp_reward`: {xp_config['daily_xp_reward']} XP for daily reward\n"
            f"💎 `emoji_xp_amount`: {xp_config['emoji_xp_amount']} XP per emoji reaction\n"
            f"⏱️ `emoji_xp_cooldown_hours`: {xp_config.get('emoji_xp_cooldown_hours', 1)} hours cooldown for emoji XP\n"
            f"🎉 `xp_invitation`: {xp_config['xp_invitation']} XP per invitation\n"
            f"🚀 `xp_boost`: {xp_config['xp_boost']} XP boost value\n"
            f"🎊 `event_xp_reward`: {events_state['event']['xp_reward']} XP for /event command\n"
            f"🎁 `gift_xp_reward`: {events_state['gift']['xp_reward']} XP for /gift command\n\n"
            "📌 **Usage:** `/setxpsettings setting:<name> value:<number>`\n"
            "📌 **Example:** `/setxpsettings setting:emoji_xp_amount value:100`"
        )
        await interaction.response.send_message(settings_info, ephemeral=True)
        return
    valid_settings = ['xp_per_message', 'max_xp_per_hour', 'daily_xp_reward', 'emoji_xp_amount', 'xp_invitation', 'xp_boost', 'emoji_xp_cooldown_hours', 'event_xp_reward', 'gift_xp_reward']
    if setting not in valid_settings:
        await interaction.response.send_message(f"❌ Invalid setting! Valid settings: {', '.join(valid_settings)}", ephemeral=True)
        return
    if value < 0:
        await interaction.response.send_message("❌ Value cannot be negative!", ephemeral=True)
        return
    if setting == 'event_xp_reward':
        old_value = events_state['event']['xp_reward']
        events_state['event']['xp_reward'] = value
        save_events_state(events_state)
        await interaction.response.send_message(f"✅ Updated `{setting}` from {old_value} to {value}! Users will now receive {value} XP with /event", ephemeral=True)
        await log_admin_action(interaction, f"Paramètre modifié : {setting}", f"{old_value} → {value}")
    elif setting == 'gift_xp_reward':
        old_value = events_state['gift']['xp_reward']
        events_state['gift']['xp_reward'] = value
        save_events_state(events_state)
        await interaction.response.send_message(f"✅ Updated `{setting}` from {old_value} to {value}! Users will now receive {value} XP with /gift", ephemeral=True)
        await log_admin_action(interaction, f"Paramètre modifié : {setting}", f"{old_value} → {value}")
    else:
        old_value = xp_config[setting]
        xp_config[setting] = value
        save_xp_config(xp_config)
        await interaction.response.send_message(f"✅ Updated `{setting}` from {old_value} to {value}!", ephemeral=True)
        await log_admin_action(interaction, f"Paramètre modifié : {setting}", f"{old_value} → {value}")


@bot.tree.command(name="setxpchannels", description="Set which channels allow XP reactions (Chef/XP-Manager+ only)")
@app_commands.describe(channels="Mention channels separated by spaces (e.g. #channel1 #channel2)")
async def setxpchannels(interaction: discord.Interaction, channels: str):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can configure XP reaction channels!", ephemeral=True)
        return
    channel_ids = [int(m) for m in re.findall(r'<#(\d+)>', channels)]
    if not channel_ids:
        await interaction.response.send_message("❌ Please mention at least one channel!\n**Usage:** `/setxpchannels channels:#channel1 #channel2`", ephemeral=True)
        return
    global xp_reaction_channels
    xp_reaction_channels = channel_ids
    save_xp_channels(xp_reaction_channels)
    channels_list = " ".join([f"<#{cid}>" for cid in channel_ids])
    await interaction.response.send_message(f"✅ XP reaction channels configured! Reactions will only work in:\n{channels_list}", ephemeral=True)
    await log_admin_action(interaction, "Salons XP réaction configurés", f"Salons : {channels_list}")


@bot.tree.command(name="xpchannels", description="View the configured XP reaction channels")
async def xpchannels(interaction: discord.Interaction):
    if not xp_reaction_channels:
        await interaction.response.send_message(
            "⚠️ No XP reaction channels configured. XP reactions work in all channels!\n**Configure with:** `/setxpchannels`",
            ephemeral=True
        )
        return
    channels_text = ""
    for ch_id in xp_reaction_channels:
        channel = bot.get_channel(ch_id)
        if channel:
            channels_text += f"• {channel.mention}\n"
        else:
            channels_text += f"• Unknown Channel (ID: {ch_id})\n"
    await interaction.response.send_message(
        f"📋 **XP Reaction Channels:**\n\n{channels_text}\n💡 Only Chef and XP Managers can give XP by reacting in these channels.",
        ephemeral=True
    )


@bot.tree.command(name="xpreaction", description="View or configure XP reaction settings (Chef/XP-Manager+ only)")
@app_commands.describe(action="'enable', 'disable', or a number of minutes. Leave empty to view status.")
async def xpreaction(interaction: discord.Interaction, action: Optional[str] = None):
    global xp_reaction_enabled, xp_reaction_timer, xp_reaction_timer_task
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can configure XP reaction settings!", ephemeral=True)
        return
    if action is None:
        status = "✅ Enabled" if xp_reaction_enabled else "❌ Disabled"
        timer_info = ""
        if xp_reaction_timer.get("expires_at"):
            expires = datetime.fromisoformat(xp_reaction_timer["expires_at"])
            now = datetime.now()
            if now < expires:
                remaining = (expires - now).total_seconds() / 60
                timer_info = f"\n⏰ Auto-disable in: {remaining:.1f} minutes"
        await interaction.response.send_message(
            f"⚙️ **XP Reaction Status:** {status}{timer_info}\n\n💡 **Usage:**\n• `/xpreaction action:enable` - Enable XP reactions permanently\n• `/xpreaction action:disable` - Disable XP reactions\n• `/xpreaction action:15` - Enable for 15 minutes",
            ephemeral=True
        )
        return
    if action.lower() == 'enable':
        xp_reaction_enabled = True
        xp_reaction_timer["enabled"] = True
        xp_reaction_timer["expires_at"] = None
        if xp_reaction_timer_task and not xp_reaction_timer_task.done():
            xp_reaction_timer_task.cancel()
        save_xp_reaction_enabled(xp_reaction_enabled)
        save_xp_reaction_timer(xp_reaction_timer)
        await interaction.response.send_message("✅ XP reactions have been **enabled** permanently!", ephemeral=True)
        await log_admin_action(interaction, "XP réactions activées (permanent)")
    elif action.lower() == 'disable':
        xp_reaction_enabled = False
        xp_reaction_timer["enabled"] = False
        xp_reaction_timer["expires_at"] = None
        if xp_reaction_timer_task and not xp_reaction_timer_task.done():
            xp_reaction_timer_task.cancel()
        save_xp_reaction_enabled(xp_reaction_enabled)
        save_xp_reaction_timer(xp_reaction_timer)
        await interaction.response.send_message("❌ XP reactions have been **disabled**!", ephemeral=True)
        await log_admin_action(interaction, "XP réactions désactivées")
    else:
        try:
            minutes = int(action)
            if minutes <= 0:
                await interaction.response.send_message("❌ Minutes must be a positive number!", ephemeral=True)
                return
            xp_reaction_enabled = True
            expires_at = datetime.now() + timedelta(minutes=minutes)
            xp_reaction_timer["enabled"] = True
            xp_reaction_timer["expires_at"] = expires_at.isoformat()
            save_xp_reaction_enabled(True)
            save_xp_reaction_timer(xp_reaction_timer)
            xp_reaction_timer_task = asyncio.create_task(schedule_xp_reaction_disable(minutes))
            await interaction.response.send_message(
                f"✅ XP reactions have been **enabled for {minutes} minutes**! They will auto-disable at {expires_at.strftime('%H:%M:%S')}.",
                ephemeral=True
            )
            await log_admin_action(interaction, f"XP réactions activées ({minutes} minutes)", f"Fin : {expires_at.strftime('%H:%M:%S')}")
        except ValueError:
            await interaction.response.send_message("❌ Invalid action! Use `enable`, `disable`, or a number of minutes.", ephemeral=True)


@bot.tree.command(name="enable", description="Enable a bot command (Chef/XP-Manager+ only)")
@app_commands.describe(command_name="The command name to enable")
@app_commands.choices(command_name=[
    app_commands.Choice(name="xp", value="xp"),
    app_commands.Choice(name="addxp", value="addxp"),
    app_commands.Choice(name="shop", value="shop"),
    app_commands.Choice(name="buy", value="buy"),
    app_commands.Choice(name="inventory", value="inventory"),
    app_commands.Choice(name="topxp", value="topxp"),
    app_commands.Choice(name="daily", value="daily"),
    app_commands.Choice(name="additem", value="additem"),
    app_commands.Choice(name="removeitem", value="removeitem"),
])
async def enable(interaction: discord.Interaction, command_name: str):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can enable/disable commands!", ephemeral=True)
        return
    command_settings[command_name] = True
    save_command_settings(command_settings)
    await interaction.response.send_message(f"✅ Command `/{command_name}` has been enabled!", ephemeral=True)
    await log_admin_action(interaction, f"Commande activée : /{command_name}")


@bot.tree.command(name="disable", description="Disable a bot command (Chef/XP-Manager+ only)")
@app_commands.describe(command_name="The command name to disable")
@app_commands.choices(command_name=[
    app_commands.Choice(name="xp", value="xp"),
    app_commands.Choice(name="addxp", value="addxp"),
    app_commands.Choice(name="shop", value="shop"),
    app_commands.Choice(name="buy", value="buy"),
    app_commands.Choice(name="inventory", value="inventory"),
    app_commands.Choice(name="topxp", value="topxp"),
    app_commands.Choice(name="daily", value="daily"),
    app_commands.Choice(name="additem", value="additem"),
    app_commands.Choice(name="removeitem", value="removeitem"),
])
async def disable(interaction: discord.Interaction, command_name: str):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only the chef and XP-Manager+ can enable/disable commands!", ephemeral=True)
        return
    command_settings[command_name] = False
    save_command_settings(command_settings)
    await interaction.response.send_message(f"✅ Command `/{command_name}` has been disabled!", ephemeral=True)
    await log_admin_action(interaction, f"Commande désactivée : /{command_name}")


@bot.tree.command(name="commandlist", description="View the status of all toggleable commands")
async def commandlist(interaction: discord.Interaction):
    toggleable_commands = ['xp', 'addxp', 'shop', 'buy', 'inventory', 'topxp', 'daily', 'additem', 'removeitem']
    message = "📋 **Command Status:**\n\n"
    for cmd in toggleable_commands:
        status = "✅ Enabled" if is_command_enabled(cmd) else "❌ Disabled"
        message += f"`/{cmd}` - {status}\n"
    message += "\n💡 **Always Available:**\n"
    message += "`/enable` - Enable a command (Chef/XP-Manager+)\n"
    message += "`/disable` - Disable a command (Chef/XP-Manager+)\n"
    message += "`/commandlist` - Show this list\n"
    message += "`/commandsinfos` - Complete command guide\n"
    message += "`/setxp` - Set XP for a user (Chef/XP-Manager+)\n"
    message += "`/addxp_all` - Add/remove XP to everyone (Chef/XP-Manager+)\n"
    message += "`/addxp_multi` - Add XP to multiple users (Chef/XP-Manager+)\n"
    message += "`/setxp_limit` - Set maximum XP limit (Chef/XP-Manager+)\n"
    message += "`/utc` - Set bot timezone (Chef/XP-Manager+)\n"
    message += "`/setxpsettings` - Configure XP values (Chef/XP-Manager+)\n"
    message += "`/setxpchannels` - Configure XP reaction channels (Chef/XP-Manager+)\n"
    message += "`/xpchannels` - View XP reaction channels\n"
    message += "`/xpreaction` - Enable/disable XP reactions (Chef/XP-Manager+)\n"
    message += "`/event` - Claim/manage events\n"
    message += "`/gift` - Claim/manage gifts\n"
    message += "`/top` - Custom leaderboard (Chef/XP-Manager+)\n"
    message += "`/backup` - Manual backup to Discord (Chef/XP-Manager+)\n"
    message += "`/resetxp` - Reset a member's XP (Chef/XP-Manager+)\n"
    message += "`/resetinventory` - Reset inventory (Chef/XP-Manager+)\n"
    message += "`/addshopitem` - Add shop item (Chef/XP-Manager+)\n"
    message += "`/removeshopitem` - Remove shop item (Chef/XP-Manager+)\n"
    message += "`/alivexp` - Show bot uptime\n"
    await interaction.response.send_message(message, ephemeral=True)


@bot.tree.command(name="commandsinfos", description="View the complete command guide")
async def commandsinfos(interaction: discord.Interaction):
    if not await check_command_channel(interaction):
        return
    msg1 = """📚 **FULL COMMAND GUIDE** 📚

**🎯 XP COMMANDS (Members):**
• `/xp` — View your XP balance (everyone)
• `/xp member:@user` — View a member's XP (Chef/XP+/XP Manager)
• `/daily` — Claim your daily XP (everyone, 24h cooldown)
• `/topxp` — Top 10 XP leaderboard (everyone)
• `/top limit:<n>` — Custom leaderboard (Chef/XP+)
• `/shop` — View the shop (everyone)
• `/buy item:<n>` — Buy an item (everyone)
• `/inventory` — View your inventory (everyone)
• `/inventory member:@user` — View a member's inventory (Chef/Admin)
• `/xpinfo` — XP system explanation (everyone, deleted after 20s)
• `/alivexp` — Bot uptime (everyone)
• `/commandsinfos` — This guide (everyone)"""

    msg2 = """**⚙️ GESTION XP (Chef / XP+) :**
• `/addxp member:@user amount:<montant>` — Ajouter/retirer des XP
• `/setxp member:@user amount:<montant>` — Définir les XP exacts
• `/addxp_all amount:<montant>` — Ajouter/retirer XP à tout le monde
• `/addxp_multi members:@u1 @u2 … amount:<montant>` — XP à plusieurs membres
• `/resetxp member:@user` — Remettre les XP d'un membre à 0
• `/resetdailyxp` — Reset le tracker XP quotidien (tous) / `/resetdailyxp member:@user` (Chef/XP+)
• `/setxp_limit limit:<montant|remove>` — Limite d'XP max par utilisateur
• `/setxpsettings setting:<paramètre> value:<valeur>` — Configurer les valeurs XP
  Paramètres : `xp_per_message`, `max_xp_per_hour`, `daily_xp_reward`, `emoji_xp_amount`, `emoji_xp_cooldown_hours`, `xp_invitation`, `xp_boost`, `event_xp_reward`, `gift_xp_reward`
• `/setxpchannels channels:#ch1 #ch2` — Définir les salons XP (réactions)
• `/xpchannels` — Voir les salons XP (tous)
• `/utc offset:<+/-offset>` — Définir le fuseau horaire du bot"""

    msg3 = """**🏪 BOUTIQUE & INVENTAIRE (Chef/XP+) :**
• `/addshopitem item_id:<id> price:<prix> name:<nom>` — Ajouter un article
• `/removeshopitem item_id:<id>` — Supprimer un article
• `/additem member:@user item_name:<article>` — Donner un article à un membre
• `/removeitem member:@user item_name:<article>` — Retirer un article d'un inventaire
• `/resetinventory member:@user` — Vider l'inventaire d'un membre

**🎉 EVENTS & GIFTS :**
• `/event` — Réclamer la récompense event (tous, si actif)
• `/event action:enable|disable|<minutes>` — Gérer l'event (Chef/XP+)
• `/gift` — Réclamer le cadeau (tous, si actif)
• `/gift action:enable|disable|<minutes>` — Gérer les cadeaux (Chef/XP+)
• `/xpreaction action:enable|disable|<minutes>` — Gérer les réactions XP (Chef/XP+)"""

    msg4 = """**📢 RAPPEL QUOTIDIEN (Chef/XP+) :**
• `/setdailymsg message:<texte>` — Personnaliser le message du rappel quotidien
  Variables : `[daily_xp_amount]`, `[emoji_xp]`
• `/resetdailymsg` — Remettre le message par défaut
• `/dailymsg` — Voir la config et la prochaine heure de rappel

**📋 SALONS DE COMMANDES (Chef/XP+) :**
• `/addcanal channel:#salon` — Ajouter un salon autorisé pour les commandes membres
• `/removecanal channel:#salon` — Retirer un salon de la liste
• `/canal` — Voir tous les salons autorisés

**🔄 RESET & BACKUP :**
• `/resetxp_all` — ⚠️ Remettre TOUS les XP à 0 (Chef uniquement, confirmation requise)
• `/backup` — Backup manuel vers Discord (Chef/XP+)

**🔧 ADMINISTRATION (Chef uniquement) :**
• `/enable command_name:<cmd>` — Activer une commande
• `/disable command_name:<cmd>` — Désactiver une commande
• `/xp_manager_plus action:enable|disable|status` — Gérer les permissions XP+
• `/commandlist` — Voir le statut des commandes

**👑 NIVEAUX DE PERMISSION :**
• **Chef (404ERROR)** — Accès total (toutes les commandes)
• **XP+** — Accès identique au Chef, sauf `/resetxp_all`
• **XP Manager** — Peut voir les XP et gérer les réactions XP
• **Membres** — Commandes de base (XP, shop, daily…) dans les salons autorisés"""

    await interaction.response.send_message(msg1)
    await interaction.followup.send(msg2)
    await interaction.followup.send(msg3)
    await interaction.followup.send(msg4)


@bot.tree.command(name="alivexp", description="Check the bot's uptime")
async def alivexp(interaction: discord.Interaction):
    if not await check_command_channel(interaction):
        return
    if bot_start_time is None:
        await interaction.response.send_message("⏰ Bot uptime information is not available yet.")
        return
    uptime = datetime.now() - bot_start_time
    days = uptime.days
    hours, remainder = divmod(uptime.seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    uptime_message = f"🤖 **Bot Uptime:**\n"
    if days > 0:
        uptime_message += f"📅 {days} day{'s' if days > 1 else ''}, "
    uptime_message += f"⏰ {hours}h {minutes}m {seconds}s\n"
    uptime_message += f"🚀 Started at: {bot_start_time.strftime('%Y-%m-%d %H:%M:%S')}"
    await interaction.response.send_message(uptime_message)


@bot.tree.command(name="xp_manager_plus", description="Manage XP-Manager+ role permissions (Chef only)")
@app_commands.describe(action="'enable', 'disable', or 'status'")
async def xp_manager_plus(interaction: discord.Interaction, action: Optional[str] = None):
    if not is_chef_only(interaction.user):
        await interaction.response.send_message("❌ Only the chef can control XP-Manager+ role permissions!", ephemeral=True)
        return
    if action is None:
        status = "✅ **ENABLED**" if xp_manager_plus_settings.get("enabled", True) else "❌ **DISABLED**"
        await interaction.response.send_message(
            f"🔧 **XP-Manager+ Role Status:** {status}\n\n"
            f"**Commands:**\n"
            f"• `/xp_manager_plus action:enable` - Enable XP-Manager+ permissions\n"
            f"• `/xp_manager_plus action:disable` - Disable XP-Manager+ permissions\n"
            f"• `/xp_manager_plus action:status` - View current status\n\n"
            f"**Note:** When disabled, users with the XP-Manager+ role will lose access to chef-level commands.",
            ephemeral=True
        )
        return
    action = action.lower()
    if action == "enable":
        xp_manager_plus_settings["enabled"] = True
        save_xp_manager_plus_settings(xp_manager_plus_settings)
        await interaction.response.send_message("✅ XP-Manager+ role permissions have been **ENABLED**!", ephemeral=True)
        await log_admin_action(interaction, "Permissions XP-Manager+ ACTIVÉES", "Les membres avec ce rôle ont maintenant accès aux commandes chef")
    elif action == "disable":
        xp_manager_plus_settings["enabled"] = False
        save_xp_manager_plus_settings(xp_manager_plus_settings)
        await interaction.response.send_message("❌ XP-Manager+ role permissions have been **DISABLED**!", ephemeral=True)
        await log_admin_action(interaction, "Permissions XP-Manager+ DÉSACTIVÉES", "Les membres avec ce rôle n'ont plus accès aux commandes chef")
    elif action == "status":
        status = "✅ **ENABLED**" if xp_manager_plus_settings.get("enabled", True) else "❌ **DISABLED**"
        role = interaction.guild.get_role(XP_MANAGER_PLUS_ROLE_ID) if interaction.guild else None
        role_mention = role.mention if role else f"<@&{XP_MANAGER_PLUS_ROLE_ID}>"
        await interaction.response.send_message(
            f"🔧 **XP-Manager+ Role Permissions Status**\n\n"
            f"**Role:** {role_mention}\n"
            f"**Status:** {status}\n\n"
            f"**Effect:** Users with the XP-Manager+ role {'**CAN**' if xp_manager_plus_settings.get('enabled', True) else '**CANNOT**'} use chef-level commands.",
            ephemeral=True
        )
    else:
        await interaction.response.send_message("❌ Invalid action! Use `enable`, `disable`, or `status`.", ephemeral=True)


@bot.tree.command(name="addcanal", description="Add a channel to the allowed command channels list (Chef/XP+ only)")
@app_commands.describe(channel="The channel to add")
async def addcanal(interaction: discord.Interaction, channel: discord.TextChannel):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only Chef and XP+ can manage command channels!", ephemeral=True)
        return
    global command_channels
    if channel.id in command_channels:
        await interaction.response.send_message(f"⚠️ {channel.mention} is already an allowed command channel.", ephemeral=True)
        return
    command_channels.append(channel.id)
    save_command_channels(command_channels)
    await interaction.response.send_message(f"✅ {channel.mention} added to allowed command channels.", ephemeral=True)
    await log_admin_action(interaction, f"Salon de commande ajouté", f"#{channel.name} ({channel.id})")


@bot.tree.command(name="removecanal", description="Remove a channel from the allowed command channels list (Chef/XP+ only)")
@app_commands.describe(channel="The channel to remove")
async def removecanal(interaction: discord.Interaction, channel: discord.TextChannel):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only Chef and XP+ can manage command channels!", ephemeral=True)
        return
    global command_channels
    if channel.id not in command_channels:
        await interaction.response.send_message(f"⚠️ {channel.mention} is not in the allowed list.", ephemeral=True)
        return
    command_channels.remove(channel.id)
    save_command_channels(command_channels)
    await interaction.response.send_message(f"✅ {channel.mention} removed from allowed command channels.", ephemeral=True)
    await log_admin_action(interaction, f"Salon de commande supprimé", f"#{channel.name} ({channel.id})")


@bot.tree.command(name="canal", description="View all allowed command channels (Chef/XP+ only)")
async def canal(interaction: discord.Interaction):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only Chef and XP+ can view command channel configuration!", ephemeral=True)
        return
    if not command_channels:
        await interaction.response.send_message("ℹ️ No command channel restriction active — all channels are allowed.", ephemeral=True)
        return
    mentions = [f"<#{cid}>" for cid in command_channels]
    await interaction.response.send_message(
        f"📋 **Allowed command channels ({len(command_channels)}):**\n" + "\n".join(f"• {m}" for m in mentions),
        ephemeral=True
    )


@bot.tree.command(name="setdailymsg", description="Customize the daily reminder message (Chef/XP+ only)")
@app_commands.describe(message="New message. Variables: [daily_xp_amount], [emoji_xp]")
async def setdailymsg(interaction: discord.Interaction, message: str):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only Chef and XP+ can change the daily reminder message!", ephemeral=True)
        return
    daily_reminder_config["message"] = message
    save_daily_reminder_config(daily_reminder_config)
    preview = format_daily_reminder_message(message)
    await interaction.response.send_message(f"✅ Daily reminder message updated!\n\n**Preview:**\n{preview}", ephemeral=True)
    await log_admin_action(interaction, "Message de rappel quotidien modifié")


@bot.tree.command(name="resetdailymsg", description="Reset the daily reminder message to default (Chef/XP+ only)")
async def resetdailymsg(interaction: discord.Interaction):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only Chef and XP+ can reset the daily reminder message!", ephemeral=True)
        return
    if "message" in daily_reminder_config:
        del daily_reminder_config["message"]
    save_daily_reminder_config(daily_reminder_config)
    preview = format_daily_reminder_message(DEFAULT_DAILY_REMINDER_MESSAGE)
    await interaction.response.send_message(f"✅ Daily reminder message reset to default!\n\n**Preview:**\n{preview}", ephemeral=True)
    await log_admin_action(interaction, "Message de rappel quotidien remis par défaut")


@bot.tree.command(name="dailymsg", description="View the daily reminder configuration (Chef/XP+ only)")
async def dailymsg(interaction: discord.Interaction):
    author_member = interaction.guild.get_member(interaction.user.id) if interaction.guild else None
    if not is_chef_level(interaction.user, author_member):
        await interaction.response.send_message("❌ Only Chef and XP+ can view the daily reminder configuration!", ephemeral=True)
        return
    template = daily_reminder_config.get("message", DEFAULT_DAILY_REMINDER_MESSAGE)
    preview = format_daily_reminder_message(template)
    scheduled_min = daily_reminder_config.get("scheduled_minute_today")
    last_sent = daily_reminder_config.get("last_sent_date", "Never")
    scheduled_str = ""
    if scheduled_min is not None:
        h = scheduled_min // 60
        m = scheduled_min % 60
        scheduled_str = f"\n⏰ **Scheduled today:** {h:02d}:{m:02d}"
    await interaction.response.send_message(
        f"📋 **Daily Reminder Config**\n"
        f"📅 **Last sent:** {last_sent}{scheduled_str}\n"
        f"📍 **Channel:** <#{DAILY_REMINDER_CHANNEL_ID}>\n\n"
        f"**Current message (raw):**\n```{template}```\n"
        f"**Preview:**\n{preview}",
        ephemeral=True
    )


@bot.tree.command(name="xpinfo", description="Learn how the XP system works")
async def xpinfo(interaction: discord.Interaction):
    if not is_command_enabled("xpinfo"):
        await interaction.response.send_message("❌ This command is currently disabled!", ephemeral=True)
        return
    if not await check_command_channel(interaction):
        return
    daily_xp = xp_config.get("daily_xp_reward", xp_config.get("xp_daily", 100))
    msg_xp = xp_config.get("xp_per_message", 10)
    emoji_xp = xp_config.get("emoji_xp_amount", 50)
    inv_xp = xp_config.get("xp_invitation", 100)
    embed = discord.Embed(
        title="📖 How does the XP system work?",
        description=(
            f"Welcome! Here's everything you need to know about **404ERROR**'s XP system.\n"
            f"For more info → <#{XP_INFO_CHANNEL_ID}>"
        ),
        color=0x5865F2
    )
    embed.add_field(
        name="💬 Messages",
        value=f"Earn **{msg_xp} XP** per message in active XP channels.",
        inline=False
    )
    embed.add_field(
        name="📅 Daily Reward",
        value=f"Use `/daily` every day to claim **{daily_xp} XP** {EMOJI_DON} (24h cooldown).",
        inline=False
    )
    embed.add_field(
        name="✨ XP Reaction",
        value=f"When XP reactions are active, a {EMOJI_DON} posted by a manager earns you **{emoji_xp} XP**.",
        inline=False
    )
    embed.add_field(
        name="🎉 Events & Gifts",
        value="When `/event` or `/gift` are active, use the command to get bonus XP!",
        inline=False
    )
    embed.add_field(
        name="📨 Invitations",
        value=f"Invite someone to the server and earn **{inv_xp} XP** {EMOJI_DON}!",
        inline=False
    )
    embed.add_field(
        name="🛒 Shop",
        value="Spend your XP in `/shop` to buy exclusive rewards.",
        inline=False
    )
    embed.add_field(
        name="📊 Useful Commands",
        value=(
            "`/xp` — View your XP balance\n"
            "`/daily` — Claim your daily XP\n"
            "`/topxp` — XP leaderboard\n"
            "`/shop` — View the shop\n"
            "`/buy item:<n>` — Buy an item\n"
            "`/inventory` — View your inventory"
        ),
        inline=False
    )
    embed.set_footer(text="404ERROR Bot • More info in #XP-Info")
    await interaction.response.send_message(embed=embed)
    msg = await interaction.original_response()
    await msg.delete(delay=20)


@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    print(f"❌ Slash command error: {error}")
    try:
        if not interaction.response.is_done():
            await interaction.response.send_message(
                "❌ An error occurred while running this command. Please try again.",
                ephemeral=True
            )
        else:
            await interaction.followup.send(
                "❌ An error occurred while running this command. Please try again.",
                ephemeral=True
            )
    except Exception:
        pass


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return
    print(f"❌ Prefix command error: {error}")


app = Flask('')

@app.route('/')
def home():
    return "Bot is alive!"

@app.route('/health')
def health():
    return {"status": "ok", "bot": str(bot.user) if bot.user else "Not connected"}

def run():
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run)
    t.start()

if __name__ == "__main__":
    keep_alive()
    token = os.environ.get("TOKEN")
    if not token:
        print("❌ Error: Missing TOKEN environment variable!")
        exit(1)
    bot.run(token)
