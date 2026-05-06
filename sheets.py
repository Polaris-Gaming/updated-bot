import os
import json
import gspread
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv

load_dotenv()

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

def get_client():
    google_json = os.getenv("GOOGLE_CREDENTIALS_JSON")

    if google_json:
        creds_dict = json.loads(google_json)
        creds = Credentials.from_service_account_info(creds_dict, scopes=SCOPES)
    else:
        creds = Credentials.from_service_account_file("service_account.json", scopes=SCOPES)

    return gspread.authorize(creds)

client = get_client()
spreadsheet = client.open(os.getenv("GOOGLE_SHEET_NAME"))

teams_sheet = spreadsheet.worksheet("Teams")
reports_sheet = spreadsheet.worksheet("Reports")


def get_team_by_number(team_number):
    records = teams_sheet.get_all_records()

    for row in records:
        if str(row.get("Team Number")) == str(team_number):
            return row

    return None


def submit_report(team_number, game_number, placement, p1_kills, p2_kills, p3_kills, p4_kills):
    reports_sheet.append_row([
        team_number,
        game_number,
        placement,
        p1_kills,
        p2_kills,
        p3_kills,
        p4_kills
    ])


def get_next_team_number():
    records = teams_sheet.get_all_records()

    numbers = []
    for row in records:
        value = row.get("Team Number")
        if str(value).isdigit():
            numbers.append(int(value))

    return max(numbers) + 1 if numbers else 1


def register_team(player1, player2, player3, player4):
    team_number = get_next_team_number()

    teams_sheet.append_row([
        team_number,
        player1,
        player2,
        player3,
        player4
    ])

    return team_number