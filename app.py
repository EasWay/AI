import os
import json
from flask import Flask, request
from heyoo import WhatsApp
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from groq import Groq
import io
from mem0 import MemoryClient
[]
app = Flask(__name__)

# --- META WHATSAPP CONFIGURATION ---
# PASTE YOUR KEYS FROM META DASHBOARD HERE:
META_TOKEN = "EAAL9ttZBxOIkBQhLRr4Db3D322ysrSi24eHhp9C3hQO9dvJL8e7gVaenmPqHSCZCQuv8j9wpqkvG2auXbfitkyUskp4TcjJwtlnLoiCaZApuZB9ZAWTsmYbSVDFmlIbQ7UEwLxcPcADFoIBzoGKdoOdNieZBJyHfabqdDwI4RpcRb5v16Og5Ypz8tp3KixXZAlOaqcI9buFuUHdOhZCGxh8V316Wngvp1ZBzfZCb1ZAgqJgu89G4FZC3uVDqx016CraFfwunbQ2Q13Fp7BG9uMM9IPpOH0ST"  # From Command Center - starts with EA...
PHONE_ID = "971454659385957"  # Your Phone Number ID from Command Center

# Initialize WhatsApp Messenger
messenger = WhatsApp(token=META_TOKEN, phone_number_id=PHONE_ID)

# --- AI CONFIGURATION ---
GROQ_API_KEY = "HIDDEN_KEY"
MEM0_API_KEY = "m0-NLdtNvuQFRhpH0BNumLwAPYDkYt2sRkTrhZ61SUq"
groq_client = Groq(api_key=GROQ_API_KEY)

# --- MEM0 CONFIGURATION (Using Mem0 Platform) ---
memory = MemoryClient(api_key=MEM0_API_KEY)

# --- MEMORY SYSTEM (Legacy - keeping for backup) ---
MEMORY_FILE = 'conversation_memory.json'

def load_memory(user_id):
    """Load conversation history for a user."""
    if not os.path.exists(MEMORY_FILE):
        return []
    try:
        with open(MEMORY_FILE, 'r') as f:
            all_memory = json.load(f)
            return all_memory.get(user_id, [])
    except:
        return []

def save_memory(user_id, messages):
    """Save conversation history for a user."""
    try:
        all_memory = {}
        if os.path.exists(MEMORY_FILE):
            with open(MEMORY_FILE, 'r') as f:
                all_memory = json.load(f)
        
        # Keep only last 20 messages to avoid token limits
        all_memory[user_id] = messages[-20:]
        
        with open(MEMORY_FILE, 'w') as f:
            json.dump(all_memory, f)
    except Exception as e:
        print(f"Memory save error: {e}")

# --- TOOL 1: SMART GMAIL SEARCH ---
def tool_gmail(query):
    """Searches Gmail everywhere: inbox, sent, drafts, trash, spam."""
    try:
        # Check if token exists
        if not os.path.exists('token.json'):
            return "⚠️ Gmail not connected. Run 'python getkey.py' first to authorize access."
        
        creds = Credentials.from_authorized_user_file('token.json')
        
        # Check if credentials are expired
        if not creds.valid:
            if creds.expired and creds.refresh_token:
                from google.auth.transport.requests import Request
                creds.refresh(Request())
                # Save refreshed token
                with open('token.json', 'w') as token:
                    token.write(creds.to_json())
            else:
                return "⚠️ Gmail token expired. Run 'python getkey.py' to re-authorize."
        
        service = build('gmail', 'v1', credentials=creds)
        
        # Build smart query filter
        q_filter = query.lower()
        search_locations = []
        
        if 'unread' in q_filter:
            search_locations = ['inbox']
        elif 'draft' in q_filter:
            search_locations = ['drafts']
        elif 'trash' in q_filter:
            search_locations = ['trash']
        elif 'spam' in q_filter:
            search_locations = ['spam']
        elif 'sent' in q_filter or 'last sent' in q_filter:
            search_locations = ['sent']
        elif 'today' in q_filter:
            # For "today" queries, check inbox and sent
            search_locations = ['inbox', 'sent']
        else:
            # Search everywhere
            search_locations = ['inbox', 'sent', 'drafts', 'trash', 'spam']
        
        all_results = []
        
        for location in search_locations:
            try:
                if location == 'inbox':
                    # Use labelIds instead of query for better compatibility
                    results = service.users().messages().list(userId='me', labelIds=['INBOX'], maxResults=10).execute()
                elif location == 'sent':
                    results = service.users().messages().list(userId='me', labelIds=['SENT'], maxResults=10).execute()
                elif location == 'drafts':
                    results = service.users().drafts().list(userId='me', maxResults=5).execute()
                    # Handle drafts differently
                    drafts = results.get('drafts', [])
                    for draft in drafts:
                        msg_id = draft['message']['id']
                        data = service.users().messages().get(userId='me', id=msg_id, format='metadata', metadataHeaders=['From', 'To', 'Subject', 'Date']).execute()
                        all_results.append((data, 'DRAFTS'))
                    continue
                elif location == 'trash':
                    results = service.users().messages().list(userId='me', labelIds=['TRASH'], maxResults=5).execute()
                elif location == 'spam':
                    results = service.users().messages().list(userId='me', labelIds=['SPAM'], maxResults=5).execute()
                
                messages = results.get('messages', [])
                for msg in messages:
                    # Use metadata format instead of full to avoid 403 errors
                    data = service.users().messages().get(userId='me', id=msg['id'], format='metadata', metadataHeaders=['From', 'To', 'Subject', 'Date']).execute()
                    
                    # Client-side filtering since we can't use server-side queries
                    headers = {h['name'].lower(): h['value'] for h in data.get('payload', {}).get('headers', [])}
                    subject = headers.get('subject', '').lower()
                    sender = headers.get('from', '').lower()
                    to = headers.get('to', '').lower()
                    date = headers.get('date', '')
                    
                    # Apply filters based on query
                    if 'today' in q_filter:
                        import datetime
                        today = datetime.datetime.now().strftime('%d %b %Y')
                        if today not in date:
                            continue
                    
                    # For "last sent" queries, we want the most recent one
                    if 'last sent' in q_filter and location == 'sent':
                        all_results.append((data, location.upper()))
                        break  # Only get the first (most recent) sent email
                    elif 'last sent' not in q_filter:
                        # For other queries, check if query terms appear in subject, sender, or recipient
                        query_terms = [term for term in query.lower().split() if term not in ['email', 'emails', 'sent', 'inbox', 'today']]
                        if not query_terms or any(term in subject or term in sender or term in to for term in query_terms):
                            all_results.append((data, location.upper()))
                    else:
                        all_results.append((data, location.upper()))
            except:
                continue
        
        if not all_results:
            return f"No emails found anywhere for: {query}"

        summary = []
        for data, location in all_results:
            # Extract headers (handle both uppercase and lowercase header names)
            headers = {h['name'].lower(): h['value'] for h in data.get('payload', {}).get('headers', [])}
            sender = headers.get('from', 'Unknown')
            to = headers.get('to', 'Unknown')
            subject = headers.get('subject', 'No Subject')
            date = headers.get('date', 'Unknown')
            
            # Note: Body content not available with metadata-only access
            email_info = f"\n📧 [{location}] Email:\n"
            email_info += f"   From: {sender}\n"
            email_info += f"   To: {to}\n"
            email_info += f"   Subject: {subject}\n"
            email_info += f"   Date: {date}\n"
            email_info += f"   (Message content not available - metadata access only)\n"
            
            summary.append(email_info)
            
        return "\n".join(summary)
    except Exception as e:
        error_msg = str(e).lower()
        if "403" in error_msg or "forbidden" in error_msg:
            return "🔒 Gmail access denied. Your token might be expired. Run 'python getkey.py' to re-authorize Gmail access."
        elif "401" in error_msg or "unauthorized" in error_msg:
            return "🔑 Gmail authentication failed. Run 'python getkey.py' to get fresh credentials."
        else:
            return f"📧 Gmail error: {e}"

# --- TOOL 2: SMART DRIVE SEARCH ---
def tool_drive(query):
    """Searches Drive for filenames or text content with full details."""
    try:
        # Check if token exists
        if not os.path.exists('token.json'):
            return "⚠️ Drive not connected. Run 'python getkey.py' first to authorize access."
        
        creds = Credentials.from_authorized_user_file('token.json')
        
        # Check if credentials are expired
        if not creds.valid:
            if creds.expired and creds.refresh_token:
                from google.auth.transport.requests import Request
                creds.refresh(Request())
                with open('token.json', 'w') as token:
                    token.write(creds.to_json())
            else:
                return "⚠️ Drive token expired. Run 'python getkey.py' to re-authorize."
        
        service = build('drive', 'v3', credentials=creds)
        
        # Search for files
        results = service.files().list(
            q=f"(name contains '{query}' or fullText contains '{query}') and mimeType != 'application/vnd.google-apps.folder'",
            pageSize=5, 
            fields="files(id, name, mimeType, webViewLink, createdTime, modifiedTime, size)"
        ).execute()
        files = results.get('files', [])
        
        if not files: 
            return "No files found."
        
        file_details = []
        for file in files:
            file_info = f"\n📄 File: {file['name']}\n"
            file_info += f"   Type: {file.get('mimeType', 'Unknown')}\n"
            file_info += f"   Link: {file.get('webViewLink', 'N/A')}\n"
            file_info += f"   Modified: {file.get('modifiedTime', 'N/A')}\n"
            
            # Try to get content
            mime = file.get('mimeType', '')
            content = None
            
            try:
                # Google Docs, Sheets, Slides
                if 'google-apps.document' in mime:
                    content = service.files().export(fileId=file['id'], mimeType='text/plain').execute()
                elif 'google-apps.spreadsheet' in mime:
                    content = service.files().export(fileId=file['id'], mimeType='text/csv').execute()
                elif 'google-apps.presentation' in mime:
                    content = service.files().export(fileId=file['id'], mimeType='text/plain').execute()
                # Plain text files
                elif 'text/' in mime or mime == 'application/json':
                    content = service.files().get_media(fileId=file['id']).execute()
                # Word, Excel, PowerPoint
                elif 'officedocument' in mime or 'msword' in mime or 'ms-excel' in mime:
                    # Export Office docs as text
                    if 'word' in mime or 'document' in mime:
                        content = service.files().export(fileId=file['id'], mimeType='text/plain').execute()
                    elif 'sheet' in mime or 'excel' in mime:
                        content = service.files().export(fileId=file['id'], mimeType='text/csv').execute()
                
                if content:
                    text = content.decode('utf-8') if isinstance(content, bytes) else content
                    file_info += f"   Content preview: {text[:500]}...\n"
                else:
                    file_info += f"   (Binary file - can't preview content)\n"
                    
            except Exception as e:
                file_info += f"   (Couldn't read content: {str(e)[:50]})\n"
            
            file_details.append(file_info)
        
        return "\n".join(file_details)
            
    except Exception as e:
        error_msg = str(e).lower()
        if "403" in error_msg or "forbidden" in error_msg:
            return "🔒 Drive access denied. Your token might be expired. Run 'python getkey.py' to re-authorize Drive access."
        elif "401" in error_msg or "unauthorized" in error_msg:
            return "🔑 Drive authentication failed. Run 'python getkey.py' to get fresh credentials."
        else:
            return f"📁 Drive error: {e}"

# --- EMAIL DRAFT MANAGEMENT ---
def get_email_draft(user_id):
    """Get the current email draft for a user."""
    try:
        with open('email_drafts.json', 'r') as f:
            drafts = json.load(f)
            return drafts.get(user_id, {})
    except:
        return {}

def save_email_draft(user_id, draft):
    """Save email draft for a user."""
    try:
        drafts = {}
        try:
            with open('email_drafts.json', 'r') as f:
                drafts = json.load(f)
        except:
            pass
        
        drafts[user_id] = draft
        with open('email_drafts.json', 'w') as f:
            json.dump(drafts, f)
    except Exception as e:
        print(f"Draft save error: {e}")

def clear_email_draft(user_id):
    """Clear email draft for a user."""
    try:
        drafts = {}
        try:
            with open('email_drafts.json', 'r') as f:
                drafts = json.load(f)
        except:
            pass
        
        if user_id in drafts:
            del drafts[user_id]
            with open('email_drafts.json', 'w') as f:
                json.dump(drafts, f)
    except Exception as e:
        print(f"Draft clear error: {e}")

# --- NAME TO EMAIL RESOLUTION ---
def resolve_email_address(name_or_email, user_id):
    """Resolve a name to an email address using memory and recent emails."""
    # If it's already an email address, return it
    if '@' in name_or_email:
        return name_or_email
    
    # Try to find the email in recent sent emails
    try:
        creds = Credentials.from_authorized_user_file('token.json')
        if creds.valid or (creds.expired and creds.refresh_token):
            if not creds.valid:
                from google.auth.transport.requests import Request
                creds.refresh(Request())
            
            service = build('gmail', 'v1', credentials=creds)
            results = service.users().messages().list(userId='me', labelIds=['SENT'], maxResults=20).execute()
            messages = results.get('messages', [])
            
            name_lower = name_or_email.lower()
            for msg in messages:
                data = service.users().messages().get(userId='me', id=msg['id'], format='metadata', metadataHeaders=['To', 'From']).execute()
                headers = {h['name'].lower(): h['value'] for h in data.get('payload', {}).get('headers', [])}
                to_header = headers.get('to', '')
                
                # Check if the name appears in the To header
                if name_lower in to_header.lower() and '@' in to_header:
                    # Extract email address from "Name <email@domain.com>" format
                    import re
                    email_match = re.search(r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', to_header)
                    if email_match:
                        return email_match.group(1)
    except:
        pass
    
    # Try to search memory for email associations
    try:
        mem_results = memory.search(
            query=f"{name_or_email} email",
            version="v2",
            filters={"user_id": user_id}
        )
        if mem_results and 'results' in mem_results:
            for mem in mem_results['results']:
                memory_text = mem['memory'].lower()
                if name_or_email.lower() in memory_text and '@' in memory_text:
                    import re
                    email_match = re.search(r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', memory_text)
                    if email_match:
                        return email_match.group(1)
    except:
        pass
    
    # Return the original if we can't resolve it
    return name_or_email

# --- SMART EMAIL HANDLER ---
def handle_email_request(user_msg, user_id, conversation_history):
    """Handle email requests with proper confirmation flow."""
    
    # Get current draft
    draft = get_email_draft(user_id)
    
    # Parse the user message for email components
    msg_lower = user_msg.lower()
    
    print(f"📧 Email Handler - Input: '{user_msg}'")
    print(f"📧 Current draft: {draft}")
    
    # Check if user is providing an email address
    import re
    email_pattern = r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
    found_emails = re.findall(email_pattern, user_msg)
    
    # Update draft based on user input
    if found_emails:
        draft['to'] = found_emails[0]
        print(f"📧 Found email: {found_emails[0]}")
    
    # Check for recipient name in initial request
    if 'send' in msg_lower and 'email' in msg_lower and 'to' in msg_lower:
        # Extract recipient name: "Send email to Barbara"
        match = re.search(r'send.*?email.*?to\s+(\w+)', msg_lower)
        if match and not draft.get('to'):
            draft['to'] = match.group(1).capitalize()
            print(f"📧 Found recipient: {draft['to']}")
    elif 'send an email to' in msg_lower:
        # Extract recipient: "Send an email to Barbara"
        match = re.search(r'send an email to\s+(\w+)', msg_lower)
        if match and not draft.get('to'):
            draft['to'] = match.group(1).capitalize()
            print(f"📧 Found recipient: {draft['to']}")
    
    # Check for message content and personalization requests
    if 'tell her' in msg_lower:
        body_match = re.search(r'tell her (.+)', user_msg, re.IGNORECASE)
        if body_match:
            draft['body'] = body_match.group(1).strip()
            print(f"📧 Found body: {draft['body'][:50]}...")
    elif 'tell him' in msg_lower:
        body_match = re.search(r'tell him (.+)', user_msg, re.IGNORECASE)
        if body_match:
            draft['body'] = body_match.group(1).strip()
            print(f"📧 Found body: {draft['body'][:50]}...")
    elif 'personalise the message' in msg_lower or 'personalize the message' in msg_lower:
        # If user wants to personalize, ask for the personalized version
        if draft.get('body'):
            return f"How would you like to personalize this message?\n\nCurrent message: {draft['body']}"
        else:
            return "What message would you like to send?"
    elif 'the message is' in msg_lower:
        # Extract message after "the message is"
        body_match = re.search(r'the message is (.+)', user_msg, re.IGNORECASE)
        if body_match:
            draft['body'] = body_match.group(1).strip()
            print(f"📧 Found body: {draft['body'][:50]}...")
    elif len(user_msg) > 20 and not any(word in msg_lower for word in ['send', 'email', 'subject', 'yes', 'no', 'great', 'header']):
        # If it's a long message without email commands, treat as body
        if not draft.get('body'):
            draft['body'] = user_msg
            print(f"📧 Using message as body: {draft['body'][:50]}...")
    
    # Check for subject requests - multiple patterns
    if 'subject' in msg_lower:
        subject_found = False
        
        # Pattern 1: "Subject is X"
        if 'subject is' in msg_lower:
            subject_match = re.search(r'subject is\s+(.+)', user_msg, re.IGNORECASE)
            if subject_match:
                draft['subject'] = subject_match.group(1).strip()
                subject_found = True
                print(f"📧 Found subject (pattern 1): {draft['subject']}")
        
        # Pattern 2: "Use X as the subject"
        elif 'as the subject' in msg_lower:
            subject_match = re.search(r'use\s+(.+?)\s+as the subject', user_msg, re.IGNORECASE)
            if subject_match:
                draft['subject'] = subject_match.group(1).strip()
                subject_found = True
                print(f"📧 Found subject (pattern 2): {draft['subject']}")
        
        # Pattern 3: "Add X as the header"
        elif 'as the header' in msg_lower:
            subject_match = re.search(r'add\s+(.+?)\s+as the header', user_msg, re.IGNORECASE)
            if subject_match:
                draft['subject'] = subject_match.group(1).strip()
                subject_found = True
                print(f"📧 Found subject (pattern 3): {draft['subject']}")
        
        # Pattern 4: Just the subject text (if we're asking for subject)
        elif not draft.get('subject') and len(user_msg.strip()) < 50 and not any(word in msg_lower for word in ['send', 'email', 'message', 'tell']):
            draft['subject'] = user_msg.strip()
            subject_found = True
            print(f"📧 Found subject (pattern 4): {draft['subject']}")
    
    # Handle confirmations and send commands
    if msg_lower in ['yes', 'send', 'send it', 'yes send', 'confirm', 'ok', 'great', 'send the email', 'send now']:
        print("📧 Send command detected")
        
        # Try to resolve name to email if needed
        if draft.get('to') and '@' not in draft.get('to', ''):
            resolved = resolve_email_address(draft['to'], user_id)
            if '@' in resolved:
                draft['to'] = resolved
                print(f"📧 Resolved email: {resolved}")
        
        # Check if we have all required fields
        missing = []
        if not draft.get('to'):
            missing.append('recipient')
        elif '@' not in draft.get('to', ''):
            missing.append('valid email address')
        if not draft.get('subject'):
            missing.append('subject')
        if not draft.get('body'):
            missing.append('message')
        
        if missing:
            save_email_draft(user_id, draft)
            return f"I still need: {', '.join(missing)}. Please provide them."
        
        # All fields present, send the email
        print(f"📧 Sending email to {draft['to']} with subject '{draft['subject']}'")
        result = tool_send_email(draft['to'], draft['subject'], draft['body'])
        clear_email_draft(user_id)
        return f"✅ {result}"
    
    # Save current draft
    save_email_draft(user_id, draft)
    
    # Build status display
    status = []
    if draft.get('to'):
        if '@' in draft['to']:
            status.append(f"📧 To: {draft['to']}")
        else:
            resolved = resolve_email_address(draft['to'], user_id)
            if '@' in resolved:
                draft['to'] = resolved
                save_email_draft(user_id, draft)
                status.append(f"� To: {resolved}")
            else:
                status.append(f"📧 To: {draft['to']} (need email address)")
    
    if draft.get('subject'):
        status.append(f"📝 Subject: {draft['subject']}")
    
    if draft.get('body'):
        body_preview = draft['body'][:50] + "..." if len(draft['body']) > 50 else draft['body']
        status.append(f"💬 Message: {body_preview}")
    
    # Determine what to ask for next
    if not draft.get('to'):
        return "Who should I send the email to?"
    elif '@' not in draft.get('to', ''):
        return f"What's {draft['to']}'s email address?"
    elif not draft.get('subject'):
        current_status = "\n".join(status) if status else ""
        return f"What should the subject be?\n\n{current_status}"
    elif not draft.get('body'):
        current_status = "\n".join(status) if status else ""
        return f"What's the message?\n\n{current_status}"
    else:
        # All fields present, ask for confirmation
        confirmation = f"Ready to send:\n" + "\n".join(status) + f"\n\nSend this email? (Reply 'yes' to send)"
        return confirmation

# --- TOOL 3: SEND EMAIL ---
def tool_send_email(to_email, subject, body):
    """Sends an email via Gmail."""
    try:
        from email.mime.text import MIMEText
        import base64
        
        # Check if token exists
        if not os.path.exists('token.json'):
            return "⚠️ Gmail not connected. Run 'python getkey.py' first to authorize access."
        
        creds = Credentials.from_authorized_user_file('token.json')
        
        # Check if credentials are expired
        if not creds.valid:
            if creds.expired and creds.refresh_token:
                from google.auth.transport.requests import Request
                creds.refresh(Request())
                with open('token.json', 'w') as token:
                    token.write(creds.to_json())
            else:
                return "⚠️ Gmail token expired. Run 'python getkey.py' to re-authorize."
        
        service = build('gmail', 'v1', credentials=creds)
        
        message = MIMEText(body)
        message['to'] = to_email
        message['subject'] = subject
        
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
        send_message = {'raw': raw}
        
        service.users().messages().send(userId='me', body=send_message).execute()
        return f"Email sent to {to_email}"
    except Exception as e:
        return f"Couldn't send the email: {e}"

# --- TOOL 4: GOOGLE SEARCH ---
def tool_google_search(query):
    """Searches Google and returns top results."""
    try:
        import requests
        from bs4 import BeautifulSoup
        
        # Use Google search with user agent
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        url = f"https://www.google.com/search?q={requests.utils.quote(query)}"
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            return "Couldn't reach Google right now."
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extract search results
        results = []
        for g in soup.find_all('div', class_='g')[:5]:  # Top 5 results
            try:
                title_elem = g.find('h3')
                link_elem = g.find('a')
                snippet_elem = g.find('div', class_=['VwiC3b', 'yXK7lf'])
                
                if title_elem and link_elem:
                    title = title_elem.get_text()
                    link = link_elem.get('href', '')
                    snippet = snippet_elem.get_text() if snippet_elem else "No description"
                    
                    results.append(f"\n🔍 {title}\n   {link}\n   {snippet[:200]}...")
            except:
                continue
        
        if not results:
            return "No results found or Google blocked the request. Try again."
        
        return "\n".join(results)
        
    except Exception as e:
        return f"Search error: {e}"

# --- TOOL 5: MEMORY MANAGEMENT ---
def tool_memory_search(query, user_id):
    """Search memories about the user."""
    try:
        results = memory.search(
            query=query,
            version="v2",
            filters={"user_id": user_id}
        )
        if results and 'results' in results:
            memories = [f"- {m['memory']}" for m in results['results'][:10]]
            return "\n".join(memories) if memories else "No memories found."
        return "No memories found."
    except Exception as e:
        return f"Memory search error: {e}"

def tool_memory_delete(query, user_id):
    """Delete specific memories."""
    try:
        # First search for matching memories
        results = memory.search(
            query=query,
            version="v2",
            filters={"user_id": user_id}
        )
        
        if not results or 'results' not in results or not results['results']:
            return "No matching memories found to delete."
        
        # Delete the matching memories
        deleted_count = 0
        for mem in results['results']:
            try:
                memory.delete(memory_id=mem['id'], version="v2")
                deleted_count += 1
            except:
                continue
        
        return f"Deleted {deleted_count} memory(ies) about: {query}"
    except Exception as e:
        return f"Memory delete error: {e}"

# --- THE BRAIN (DECISION MAKER) ---
def decide_tool(user_msg, conversation_history=None):
    """Asks AI which tool to use."""
    
    # Add conversation context for better decision making
    context = ""
    if conversation_history:
        recent_messages = conversation_history[-4:]  # Last 2 exchanges
        context = "\n\nRecent conversation context:\n"
        for msg in recent_messages:
            role = msg.get('role', 'unknown')
            content = msg.get('content', '')[:100]  # Truncate long messages
            context += f"{role}: {content}\n"
    
    prompt = """You are a router. Analyze the user's message and decide which tool to use.

Available tools:
1. GMAIL - for reading emails, checking inbox, finding messages
2. DRIVE - for finding files, docs, resume, notes in Google Drive
3. EMAIL_COMPOSE - for composing and sending emails (handles the complete flow)
4. GOOGLE_SEARCH - for searching the web, looking up information, facts, news
5. MEMORY_SEARCH - for searching what you remember about the user
6. MEMORY_DELETE - for forgetting/deleting specific memories (extract what to forget)
7. CHAT - for normal conversation, questions, coding help, greetings

IMPORTANT FOR EMAIL_COMPOSE:
- Use EMAIL_COMPOSE for ANY email-related request: sending, composing, adding subjects, providing addresses, confirming sends
- This includes: "send email", "email X", "add subject", "use Y as subject", "yes send", email addresses, etc.
- EMAIL_COMPOSE handles the complete email flow with confirmations

Return ONLY valid JSON:
- GMAIL: {"tool": "GMAIL", "query": "search terms"}
- DRIVE: {"tool": "DRIVE", "query": "search terms"}
- EMAIL_COMPOSE: {"tool": "EMAIL_COMPOSE"}
- GOOGLE_SEARCH: {"tool": "GOOGLE_SEARCH", "query": "search terms"}
- MEMORY_SEARCH: {"tool": "MEMORY_SEARCH", "query": "what to search"}
- MEMORY_DELETE: {"tool": "MEMORY_DELETE", "query": "what to forget"}
- CHAT: {"tool": "CHAT"}

""" + context + f"\n\nUser message: {user_msg}"
    
    try:
        response = groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
            temperature=0.1
        )
        clean_text = response.choices[0].message.content.replace("```json", "").replace("```", "").strip()
        return json.loads(clean_text)
    except:
        return {"tool": "CHAT"}

# --- WEBHOOK VERIFICATION (Meta checks this URL) ---
VERIFY_TOKEN = "my_secret_password"  # Use this when setting up webhook in Meta Dashboard

# --- MAIN SERVER ---
@app.route('/whatsapp', methods=['GET', 'POST'])
def whatsapp():
    # GET request - Webhook verification
    if request.method == 'GET':
        if request.args.get("hub.verify_token") == VERIFY_TOKEN:
            return request.args.get("hub.challenge")
        return "Invalid verification token", 403
    
    # POST request - Incoming messages
    data = request.get_json()
    
    try:
        # Check if it's a valid message
        if not data.get('entry', [{}])[0].get('changes', [{}])[0].get('value', {}).get('messages'):
            return "OK", 200
        
        # Extract message info
        msg_info = data['entry'][0]['changes'][0]['value']['messages'][0]
        user_phone = msg_info['from']  # User's WhatsApp number
        incoming_msg = msg_info.get('text', {}).get('body', '').strip()
        
        if not incoming_msg:
            return "OK", 200
        
        print(f"User ({user_phone}): {incoming_msg}")
        
        # Load conversation memory (legacy)
        conversation_history = load_memory(user_phone)
        
        # Get Mem0 memories for context
        memory_context = ""
        try:
            # Search with proper v2 filters
            mem0_memories = memory.search(
                query=incoming_msg,
                version="v2",
                filters={"user_id": user_phone}
            )
            if mem0_memories and 'results' in mem0_memories:
                memory_context = "\n".join([f"- {m['memory']}" for m in mem0_memories['results'][:5]])
        except Exception as e:
            print(f"Mem0 search error: {e}")
            memory_context = ""
        
        # 1. DECIDE
        decision = decide_tool(incoming_msg, conversation_history)
        tool_name = decision.get('tool')
        search_query = decision.get('query')
        
        # Enhanced logging for debugging
        print(f"🤖 AI Decision: Use {tool_name}")
        if tool_name == "SEND_EMAIL":
            print(f"   To: {decision.get('to')}")
            print(f"   Subject: {decision.get('subject')}")
            print(f"   Body: {decision.get('body')}")
        elif search_query:
            print(f"   Query: {search_query}")
        else:
            print(f"   Query: None")

        # 2. ACT
        if tool_name == "GMAIL":
            data = tool_gmail(search_query)
            final_prompt = f"User asked: '{incoming_msg}'. Here's what I found: {data}. Reply naturally and helpfully."
            
        elif tool_name == "DRIVE":
            data = tool_drive(search_query)
            final_prompt = f"User asked: '{incoming_msg}'. Here's what I found: {data}. Reply naturally, mention file names, locations, and content."
            
        elif tool_name == "EMAIL_COMPOSE":
            result = handle_email_request(incoming_msg, user_phone, conversation_history)
            print(f"📧 Email handler result: {result}")
            final_prompt = f"IMPORTANT: The email system said: '{result}'. You MUST respond with EXACTLY what the email system said. Do NOT make up information about emails being sent. Do NOT add your own interpretation. Just relay the exact message from the email system."
            
        elif tool_name == "SEND_EMAIL":
            # Legacy support - redirect to EMAIL_COMPOSE
            result = handle_email_request(incoming_msg, user_phone, conversation_history)
            final_prompt = f"User message: '{incoming_msg}'. Email system response: {result}. Reply naturally based on the email system response."
            
        elif tool_name == "GOOGLE_SEARCH":
            data = tool_google_search(search_query)
            final_prompt = f"User asked: '{incoming_msg}'. Search results: {data}. Summarize the key findings naturally."
            
        elif tool_name == "MEMORY_SEARCH":
            data = tool_memory_search(search_query, user_phone)
            print(f"📝 Memory search results: {data}")
            final_prompt = f"User asked: '{incoming_msg}'. What you remember: {data}. Answer directly based on what you know."
            
        elif tool_name == "MEMORY_DELETE":
            data = tool_memory_delete(search_query, user_phone)
            final_prompt = f"User asked: '{incoming_msg}'. Result: {data}. Confirm what you forgot."
            
        else: # CHAT
            data = None
            final_prompt = incoming_msg

        # 3. REPLY with memory
        system_prompt = f"""You are Jarvis - sharp, efficient, and human. You remember everything.

{f"What you know: {memory_context}" if memory_context else ""}

Rules:
- Keep responses SHORT (1-3 sentences max)
- Be direct and natural, like texting a smart friend
- No fluff, no "I'm here to help", no robotic phrases
- When user confirms something, just do it
- Sound human, not like an AI trying to sound human"""

        # Build messages with history
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(conversation_history[-10:])  # Last 10 messages for context
        messages.append({"role": "user", "content": final_prompt})
        
        chat_completion = groq_client.chat.completions.create(
            messages=messages,
            model="llama-3.3-70b-versatile",
            temperature=0.7
        )
        
        ai_response = chat_completion.choices[0].message.content
        
        # Send reply via Meta WhatsApp API
        try:
            messenger.send_message(ai_response, user_phone)
            print(f"✅ Bot: {ai_response}")
        except Exception as send_error:
            print(f"❌ WhatsApp send error: {send_error}")
            # If it's the "not in allowed list" error, show helpful message
            if "131030" in str(send_error) or "not in allowed list" in str(send_error).lower():
                print("\n⚠️  ACTION REQUIRED:")
                print("   Your phone number is not verified in Meta Dashboard!")
                print("   Go to: Meta Dashboard > Configuration > Phone Numbers")
                print("   Add your WhatsApp number and verify it with the code they send.\n")
        
        # Save to Mem0 (intelligent memory extraction)
        try:
            memory.add(
                messages=[
                    {"role": "user", "content": incoming_msg},
                    {"role": "assistant", "content": ai_response}
                ],
                user_id=user_phone,
                version="v2"
            )
            print(f"✓ Mem0 memory saved for {user_phone}")
        except Exception as e:
            print(f"Mem0 save error: {e}")
        
        # Save to legacy memory (backup)
        conversation_history.append({"role": "user", "content": incoming_msg})
        conversation_history.append({"role": "assistant", "content": ai_response})
        save_memory(user_phone, conversation_history)
        
        return "OK", 200
        
    except Exception as e:
        print(f"Error processing message: {e}")
        return "OK", 200

if __name__ == '__main__':
    app.run(port=5000)