import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

from sheets import get_team_by_number, submit_report, register_team

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


class ReportDetailsModal(discord.ui.Modal, title="Submit Report Details"):
    def __init__(self, team_number, game_number):
        super().__init__()

        self.team_number = team_number
        self.game_number = game_number
        self.team = get_team_by_number(team_number)

        self.placement = discord.ui.TextInput(
            label="Placement",
            placeholder="Example: 1",
            required=True,
            max_length=3
        )

        self.p1_kills = discord.ui.TextInput(
            label=f"{self.team.get('Player 1', 'Player 1')} Kills",
            placeholder="Example: 8",
            required=True,
            max_length=3
        )

        self.p2_kills = discord.ui.TextInput(
            label=f"{self.team.get('Player 2', 'Player 2')} Kills",
            placeholder="Example: 6",
            required=True,
            max_length=3
        )

        self.p3_kills = discord.ui.TextInput(
            label=f"{self.team.get('Player 3', 'Player 3')} Kills",
            placeholder="Example: 4",
            required=True,
            max_length=3
        )

        self.p4_kills = discord.ui.TextInput(
            label=f"{self.team.get('Player 4', 'Player 4')} Kills",
            placeholder="Example: 3",
            required=True,
            max_length=3
        )

        self.add_item(self.placement)
        self.add_item(self.p1_kills)
        self.add_item(self.p2_kills)
        self.add_item(self.p3_kills)
        self.add_item(self.p4_kills)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            submit_report(
                team_number=self.team_number,
                game_number=self.game_number,
                placement=self.placement.value,
                p1_kills=self.p1_kills.value,
                p2_kills=self.p2_kills.value,
                p3_kills=self.p3_kills.value,
                p4_kills=self.p4_kills.value
            )

            await interaction.response.send_message(
                f"✅ Report submitted!\n\n"
                f"**Team Number:** {self.team_number}\n"
                f"**Game Number:** {self.game_number}\n"
                f"**Placement:** {self.placement.value}",
                ephemeral=True
            )

        except Exception as e:
            await interaction.response.send_message(
                f"❌ Error submitting report: {e}",
                ephemeral=True
            )


class ReportStartModal(discord.ui.Modal, title="Start Match Report"):
    team_number = discord.ui.TextInput(
        label="Team Number",
        placeholder="Example: 1",
        required=True,
        max_length=5
    )

    game_number = discord.ui.TextInput(
        label="Game Number",
        placeholder="Example: 1",
        required=True,
        max_length=3
    )

    async def on_submit(self, interaction: discord.Interaction):
        team = get_team_by_number(self.team_number.value)

        if not team:
            await interaction.response.send_message(
                f"❌ Team #{self.team_number.value} was not found.",
                ephemeral=True
            )
            return

        await interaction.response.send_modal(
            ReportDetailsModal(
                team_number=self.team_number.value,
                game_number=self.game_number.value
            )
        )


class RegisterTeamModal(discord.ui.Modal, title="Register Team"):
    player1 = discord.ui.TextInput(
        label="Player 1",
        placeholder="Enter Player 1 name",
        required=True
    )

    player2 = discord.ui.TextInput(
        label="Player 2",
        placeholder="Enter Player 2 name",
        required=True
    )

    player3 = discord.ui.TextInput(
        label="Player 3",
        placeholder="Enter Player 3 name",
        required=True
    )

    player4 = discord.ui.TextInput(
        label="Player 4",
        placeholder="Enter Player 4 name",
        required=True
    )

    async def on_submit(self, interaction: discord.Interaction):
        try:
            team_number = register_team(
                self.player1.value,
                self.player2.value,
                self.player3.value,
                self.player4.value
            )

            await interaction.response.send_message(
                f"✅ Team registered successfully!\n\n"
                f"**Team Number:** {team_number}\n"
                f"**Players:** {self.player1.value}, {self.player2.value}, {self.player3.value}, {self.player4.value}",
                ephemeral=True
            )

        except Exception as e:
            await interaction.response.send_message(
                f"❌ Error registering team: {e}",
                ephemeral=True
            )


@bot.tree.command(name="report", description="Submit a match report")
async def report(interaction: discord.Interaction):
    await interaction.response.send_modal(ReportStartModal())


@bot.tree.command(name="registerteam", description="Register a new team")
async def registerteam(interaction: discord.Interaction):
    await interaction.response.send_modal(RegisterTeamModal())


@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"✅ Bot is online as {bot.user}")


bot.run(TOKEN)