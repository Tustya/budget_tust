"""Клиент подключения к Google Sheets API."""
import gspread
from gspread import Worksheet
from oauth2client.service_account import ServiceAccountCredentials

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


class SpreadSheetClient:
    """Подключение к таблице по service account и spreadsheet id."""

    def __init__(self, credentials_path: str, spreadsheet_id: str) -> None:
        self._credentials = ServiceAccountCredentials.from_json_keyfile_name(
            credentials_path, scopes=SCOPES
        )
        self._client = gspread.authorize(self._credentials)
        self._spreadsheet = self._client.open_by_key(spreadsheet_id)

    def get_spreadsheet(self):
        return self._spreadsheet

    def get_worksheets(self) -> list[Worksheet]:
        return self._spreadsheet.worksheets()
