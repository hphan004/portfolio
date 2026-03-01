"""
Google Sheets API wrapper.
Provides simple read/write/append/clear/info operations used as agent tools.
"""

from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


def get_sheets_service(credentials_path: str):
    """Build and return an authenticated Sheets API service."""
    creds = Credentials.from_service_account_file(credentials_path, scopes=SCOPES)
    return build("sheets", "v4", credentials=creds).spreadsheets()


def get_spreadsheet_info(service, spreadsheet_id: str) -> dict:
    """
    Return the spreadsheet title and a list of sheets with their dimensions.
    """
    try:
        result = service.get(spreadsheetId=spreadsheet_id).execute()
        return {
            "title": result["properties"]["title"],
            "sheets": [
                {
                    "title": s["properties"]["title"],
                    "sheet_id": s["properties"]["sheetId"],
                    "row_count": s["properties"]["gridProperties"]["rowCount"],
                    "column_count": s["properties"]["gridProperties"]["columnCount"],
                }
                for s in result.get("sheets", [])
            ],
        }
    except HttpError as e:
        return {"error": str(e)}


def read_range(service, spreadsheet_id: str, range_name: str) -> list:
    """
    Read values from a range.
    Returns a 2-D list of cell values (strings). Empty cells are omitted by the API.
    """
    try:
        result = (
            service.values()
            .get(spreadsheetId=spreadsheet_id, range=range_name)
            .execute()
        )
        return result.get("values", [])
    except HttpError as e:
        return {"error": str(e)}


def write_range(
    service, spreadsheet_id: str, range_name: str, values: list
) -> dict:
    """
    Write a 2-D list of values into a range.
    Uses USER_ENTERED so formulas like =SUM(...) are interpreted correctly.
    """
    try:
        body = {"values": values}
        result = (
            service.values()
            .update(
                spreadsheetId=spreadsheet_id,
                range=range_name,
                valueInputOption="USER_ENTERED",
                body=body,
            )
            .execute()
        )
        return {
            "updated_range": result.get("updatedRange"),
            "updated_rows": result.get("updatedRows"),
            "updated_columns": result.get("updatedColumns"),
            "updated_cells": result.get("updatedCells"),
        }
    except HttpError as e:
        return {"error": str(e)}


def append_rows(
    service, spreadsheet_id: str, range_name: str, values: list
) -> dict:
    """
    Append rows after the last row that contains data in the given range/sheet.
    """
    try:
        body = {"values": values}
        result = (
            service.values()
            .append(
                spreadsheetId=spreadsheet_id,
                range=range_name,
                valueInputOption="USER_ENTERED",
                insertDataOption="INSERT_ROWS",
                body=body,
            )
            .execute()
        )
        updates = result.get("updates", {})
        return {
            "updated_range": updates.get("updatedRange"),
            "updated_rows": updates.get("updatedRows"),
            "updated_cells": updates.get("updatedCells"),
        }
    except HttpError as e:
        return {"error": str(e)}


def clear_range(service, spreadsheet_id: str, range_name: str) -> dict:
    """Clear all values from a range (formatting is preserved)."""
    try:
        result = (
            service.values()
            .clear(spreadsheetId=spreadsheet_id, range=range_name)
            .execute()
        )
        return {"cleared_range": result.get("clearedRange")}
    except HttpError as e:
        return {"error": str(e)}
