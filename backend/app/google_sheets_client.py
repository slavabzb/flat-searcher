import pickle
from pathlib import Path

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
CREDENTIALS_FILE = "credentials.json"
TOKEN_FILE = "token.pickle"


def get_credentials_path() -> Path:
    """Get the path to credentials.json (in app root)."""
    return Path(__file__).parent.parent / CREDENTIALS_FILE


def get_token_path() -> Path:
    """Get the path to token.pickle (in app root)."""
    return Path(__file__).parent.parent / TOKEN_FILE


def authenticate():
    """Authenticate and return the Sheets API client."""
    creds = None
    token_path = get_token_path()
    creds_path = get_credentials_path()

    # Load existing token
    if token_path.exists():
        with open(token_path, "rb") as token:
            creds = pickle.load(token)

    # Refresh or create new token
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(creds_path), SCOPES)
            creds = flow.run_local_server(port=0)

        # Save token for future use
        with open(token_path, "wb") as token:
            pickle.dump(creds, token)

    return build("sheets", "v4", credentials=creds)


def create_spreadsheet(title: str) -> str:
    """
    Create a new Google Sheet.

    Args:
        title: Title of the spreadsheet

    Returns:
        Spreadsheet ID
    """
    service = authenticate()
    spreadsheet = {
        "properties": {"title": title},
        "sheets": [{"properties": {"title": "Results"}}],
    }
    result = service.spreadsheets().create(body=spreadsheet).execute()
    return result["spreadsheetId"]


def write_rows(sheet_id: str, sheet_name: str, values: list) -> dict:
    """
    Write multiple rows to a sheet (starting from row 1).

    Args:
        sheet_id: Google Sheet ID
        sheet_name: Name of the sheet tab
        values: List of lists [[row1], [row2], ...]

    Returns:
        API response
    """
    service = authenticate()
    body = {"values": values}
    result = (
        service.spreadsheets()
        .values()
        .update(
            spreadsheetId=sheet_id,
            range=f"{sheet_name}!A1",
            valueInputOption="USER_ENTERED",
            body=body,
        )
        .execute()
    )
    return result


def get_spreadsheet_url(sheet_id: str) -> str:
    """Get the public URL for a spreadsheet."""
    return f"https://docs.google.com/spreadsheets/d/{sheet_id}/edit"


def format_header_row(sheet_id: str, sheet_name: str) -> None:
    """Format the first row as header (bold, colored background)."""
    service = authenticate()

    request = service.spreadsheets().batchUpdate(
        spreadsheetId=sheet_id,
        body={
            "requests": [
                {
                    "repeatCell": {
                        "range": {
                            "sheetId": 0,
                            "startRowIndex": 0,
                            "endRowIndex": 1,
                        },
                        "cell": {
                            "userEnteredFormat": {
                                "backgroundColor": {
                                    "red": 0.2,
                                    "green": 0.4,
                                    "blue": 0.8,
                                },
                                "textFormat": {
                                    "bold": True,
                                    "foregroundColor": {"red": 1, "green": 1, "blue": 1},
                                },
                            }
                        },
                        "fields": "userEnteredFormat",
                    }
                },
                {
                    "autoResizeDimensions": {
                        "dimensions": {
                            "sheetId": 0,
                            "dimension": "COLUMNS",
                            "startIndex": 0,
                            "endIndex": 15,
                        }
                    }
                },
                {
                    "updateSheetProperties": {
                        "properties": {
                            "sheetId": 0,
                            "gridProperties": {
                                "frozenRowCount": 1,
                            }
                        },
                        "fields": "gridProperties.frozenRowCount",
                    }
                }
            ]
        },
    )
    request.execute()
