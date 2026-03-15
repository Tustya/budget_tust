"""Интеграция с Google Sheets: клиент, сервис операций и фабрика."""
from google_sheets.client import SpreadSheetClient
from google_sheets.sheets_client import ExpenseSheetService


def create_expense_service(
    credentials_path: str,
    spreadsheet_id: str,
    worksheet_name: str | None = None,
) -> ExpenseSheetService:
    """
    Фабрика: создаёт клиент и сервис работы с листом расходов.
    Удобно для подмены в тестах и единой точки создания зависимостей.
    """
    client = SpreadSheetClient(
        credentials_path=credentials_path,
        spreadsheet_id=spreadsheet_id,
    )
    return ExpenseSheetService(client, worksheet_name=worksheet_name)


__all__ = ["SpreadSheetClient", "ExpenseSheetService", "create_expense_service"]
