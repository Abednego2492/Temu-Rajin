"""Gmail integration for Personal Finance Assistant."""
import os
import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from email.mime.audio import MIMEAudio
from email.mime.base import MIMEBase
from email import encoders
from typing import List, Dict, Any, Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from finance_assistant.config import get_settings

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

class GmailService:
    def __init__(self):
        self.settings = get_settings()
        self.creds = None
        self.service = None
        
    def authenticate(self):
        """Authenticate with Gmail API."""
        creds = None
        # The file token.json stores the user's access and refresh tokens, and is
        # created automatically when the authorization flow completes for the first
        # time.
        if os.path.exists('token.json'):
            creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        # If there are no (valid) credentials available, let the user log in.
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', SCOPES)
                creds = flow.run_local_server(port=0)
            # Save the credentials for the next run
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
        
        self.creds = creds
        self.service = build('gmail', 'v1', credentials=creds)
    
    def list_messages(self, query: str = '', max_results: int = 10) -> List[Dict]:
        """List messages matching the query."""
        try:
            # Call the Gmail API to fetch INBOX
            results = self.service.users().messages().list(
                userId='me', q=query, maxResults=max_results).execute()
            messages = results.get('messages', [])
            return messages
        except HttpError as error:
            print(f'An error occurred: {error}')
            return []
    
    def get_message(self, msg_id: str) -> Dict:
        """Get a message by ID."""
        try:
            message = self.service.users().messages().get(userId='me', id=msg_id).execute()
            return message
        except HttpError as error:
            print(f'An error occurred: {error}')
            return {}
    
    def get_message_content(self, msg_id: str) -> Dict[str, Any]:
        """Extract useful content from a message."""
        try:
            message = self.service.users().messages().get(userId='me', id=msg_id, format='full').execute()
            
            # Extract headers
            headers = message['payload']['headers']
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), '')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), '')
            date = next((h['value'] for h in headers if h['name'] == 'Date'), '')
            
            # Extract body
            body = self._get_body(message['payload'])
            
            return {
                'id': msg_id,
                'subject': subject,
                'sender': sender,
                'date': date,
                'body': body,
                'snippet': message.get('snippet', '')
            }
        except HttpError as error:
            print(f'An error occurred: {e}')
            return {}
    
    def _get_body(self, payload) -> str:
        """Extract the body from the message payload."""
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body']['data']
                    return base64.urlsafe_b64decode(data).decode('utf-8')
                elif part['mimeType'] == 'text/html':
                    # We'll use plain text if available, otherwise HTML
                    data = part['body']['data']
                    return base64.urlsafe_b64decode(data).decode('utf-8')
        else:
            # No parts, just a body
            data = payload['body']['data']
            return base64.urlsafe_b64decode(data).decode('utf-8')
        return ''
    
    def search_recent_bills(self, days: int = 7) -> List[Dict]:
        """Search for recent bills or transaction emails."""
        # This is a simplified search - in practice, you'd want to look for
        # emails from known merchants, banks, etc.
        query = f'newer_than:{days}d (invoice OR receipt OR bill OR payment OR transaction)'
        messages = self.list_messages(query=query, max_results=20)
        
        results = []
        for msg in messages:
            content = self.get_message_content(msg['id'])
            if content:
                results.append(content)
        
        return results

# Global instance
gmail_service = GmailService()

def init_gmail():
    """Initialize Gmail service."""
    try:
        gmail_service.authenticate()
        print("Gmail service initialized successfully")
        return True
    except Exception as e:
        print(f"Failed to initialize Gmail service: {e}")
        return False

def get_recent_transactions_from_gmail(days: int = 7) -> List[Dict]:
    """Get recent transaction-like emails from Gmail."""
    if not gmail_service.service:
        if not init_gmail():
            return []
    
    return gmail_service.search_recent_bills(days=days)