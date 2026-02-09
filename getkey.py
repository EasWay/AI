import os
from google_auth_oauthlib.flow import InstalledAppFlow

# These are the permissions we are asking for
SCOPES = [
    # Gmail scopes
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.compose',
    'https://www.googleapis.com/auth/gmail.modify',
    'https://www.googleapis.com/auth/gmail.labels',
    'https://www.googleapis.com/auth/gmail.metadata',
    # Drive scopes
    'https://www.googleapis.com/auth/drive',
    'https://www.googleapis.com/auth/drive.file',
    'https://www.googleapis.com/auth/drive.appdata',
    'https://www.googleapis.com/auth/drive.metadata',
    'https://www.googleapis.com/auth/drive.metadata.readonly',
    'https://www.googleapis.com/auth/drive.photos.readonly',
]

def generate_token():
    # Check if the downloaded credentials file exists
    if not os.path.exists('credentials.json'):
        print("❌ ERROR: 'credentials.json' not found!")
        print("Please put the file from Google Cloud Console in this folder.")
        return

    # Start the login flow
    print("🚀 Opening browser to log in...")
    flow = InstalledAppFlow.from_client_secrets_file(
        'credentials.json', SCOPES)
    
    # This opens your default web browser
    creds = flow.run_local_server(port=0)

    # Save the resulting token
    with open('token.json', 'w') as token:
        token.write(creds.to_json())
    
    print("\n✅ SUCCESS! 'token.json' has been created.")
    print("You can now run your main bot script. You won't need to log in again.")

if __name__ == '__main__':
    generate_token()