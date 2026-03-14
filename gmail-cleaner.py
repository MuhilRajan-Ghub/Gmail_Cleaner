import base64
import requests
from email import message_from_bytes
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# ===================== SETTINGS =====================

SCOPES = [
    'https://www.googleapis.com/auth/gmail.modify',
    'https://www.googleapis.com/auth/gmail.settings.basic'
]

# Emails From These Domains Are Kept And Future Emails Are Not Blocked
WHITELIST_DOMAINS = [
]

# Promotional Emails From These Domains Are Deleted And Future Emails Are Not Blocked
ACCOUNT_DOMAINS = [
]

# Emails Older Than The Specified Number Of Days Are Deleted
OLDER_THAN_DAYS = 7

# Dry Run Setting To Simulate A Run
DRY_RUN = False   


# ===================== AUTH =====================

def gmail_auth():
    flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
    creds = flow.run_local_server(port=0)
    return build('gmail', 'v1', credentials=creds)


# ===================== HELPER FUNCTIONS =====================

def is_whitelisted(email):
    email = email.lower()
    for domain in WHITELIST_DOMAINS:
        if domain in email:
            return True
    return False


def is_account_service(email):
    email = email.lower()
    for domain in ACCOUNT_DOMAINS:
        if domain in email:
            return True
    return False


def extract_email(sender):
    if "<" in sender:
        return sender.split("<")[1].replace(">", "").strip()
    return sender.strip()


def get_messages(service):
    query = f'category:promotions older_than:{OLDER_THAN_DAYS}d'
    results = service.users().messages().list(
        userId='me',
        q=query,
        maxResults=100
    ).execute()

    return results.get('messages', [])


def get_email_data(service, msg_id):
    msg = service.users().messages().get(
        userId='me',
        id=msg_id,
        format='raw'
    ).execute()

    raw = base64.urlsafe_b64decode(msg['raw'])
    email_msg = message_from_bytes(raw)

    sender = email_msg['From']
    unsubscribe = email_msg.get('List-Unsubscribe')

    return sender, unsubscribe


def unsubscribe(link):
    if not link:
        return

    link = link.split(",")[0].strip("<> ")

    if DRY_RUN:
        print("   [DRY RUN] Would unsubscribe:", link)
        return

    try:
        if link.startswith("mailto:"):
            print("   Mail unsubscribe skipped")
            return

        requests.get(link, timeout=10)
        print("   Unsubscribed")
    except:
        print("   Unsubscribe failed")


def delete_all_from_sender(service, sender_email):

    print("   Deleting past emails from:", sender_email)

    if DRY_RUN:
        print("   [DRY RUN] Skipping deletion")
        return

    query = f"from:{sender_email}"
    results = service.users().messages().list(userId='me', q=query).execute()

    messages = results.get('messages', [])

    for msg in messages:
        service.users().messages().trash(
            userId='me',
            id=msg['id']
        ).execute()


def create_block_filter(service, sender_email):

    if is_account_service(sender_email):
        print("   >>> NOT BLOCKED (account service)")
        return

    if DRY_RUN:
        print("   [DRY RUN] Would block future emails")
        return

    filter_body = {
        "criteria": {"from": sender_email},
        "action": {
            "removeLabelIds": ["INBOX"],
            "addLabelIds": ["TRASH"]
        }
    }

    try:
        service.users().settings().filters().create(
            userId='me',
            body=filter_body
        ).execute()

        print("   Future emails blocked")

    except:
        print("   Filter exists or failed")


# ===================== MAIN =====================

def main():

    print("\n===== Gmail Cleaner Started =====\n")

    service = gmail_auth()

    messages = get_messages(service)

    print(f"Found {len(messages)} candidate promotional emails\n")

    processed = set()

    for msg in messages:

        sender, unsub = get_email_data(service, msg['id'])
        sender_email = extract_email(sender)

        if sender_email in processed:
            continue

        processed.add(sender_email)

        print("Sender:", sender_email)

        if is_whitelisted(sender_email):
            print("   >>> SKIPPED (WHITELIST PROTECTED)\n")
            continue

        unsubscribe(unsub)
        delete_all_from_sender(service, sender_email)
        create_block_filter(service, sender_email)

        print()

    print("\n===== Finished =====\n")


if __name__ == "__main__":
    main()