import os
import logging
from google.oauth2 import service_account
from googleapiclient.discovery import build
from bot.core.config import settings

logger = logging.getLogger(__name__)

class GoogleSheetsService:
    def __init__(self):
        self.creds_path = settings.GOOGLE_CREDS_PATH
        self.spreadsheet_id = settings.GOOGLE_SHEET_ID
        self.scopes = ['https://www.googleapis.com/auth/spreadsheets']
        self.service = None
        
        if os.path.exists(self.creds_path):
            try:
                creds = service_account.Credentials.from_service_account_file(
                    self.creds_path, scopes=self.scopes)
                self.service = build('sheets', 'v4', credentials=creds)
            except Exception as e:
                logger.error(f"Failed to load Google Sheets credentials: {e}")
        else:
            logger.warning(f"Google credentials path {self.creds_path} does not exist.")

    async def append_user(self, user_info: list):
        if not self.service:
            logger.error("Google Sheets service not initialized.")
            return
        
        try:
            sheet = self.service.spreadsheets()
            body = {'values': [user_info]}
            result = sheet.values().append(
                spreadsheetId=self.spreadsheet_id,
                range="A1",
                valueInputOption="RAW",
                body=body
            ).execute()
            logger.info(f"Appended user info to sheet: {result.get('updates').get('updatedCells')} cells updated.")
        except Exception as e:
            logger.error(f"Error appending to Google Sheets: {e}")

sheets_service = GoogleSheetsService()
