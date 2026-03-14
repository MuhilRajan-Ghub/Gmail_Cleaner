# Gmail Cleaner

Automatically unsubscribe from promotional emails, delete old promotional messages, and block future spam senders from your Gmail account.

This script connects to the Gmail API and performs the following actions safely:

* Unsubscribes from promotional mailing lists
* Deletes old promotional emails
* Blocks future emails from spam senders
* Protects important domains from deletion

---

# Installation

Clone the repository

```bash
git clone https://github.com/yourusername/gmail-promotion-cleaner.git
cd gmail-promotion-cleaner
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

# Setup Google Gmail API

You must create OAuth credentials to allow the script to access your Gmail.

### Step 1: Create a Google Cloud Project

Go to: https://console.cloud.google.com/

Create a new project.

### Step 2: Enable Gmail API

Navigate to: APIs & Services → Library

Search for: Gmail API

Enable it.

### Step 3: Create OAuth Credentials

Go to: APIs & Services → Credentials

Create credentials → **OAuth Client ID**

Application type: Desktop Application

Download the credentials JSON file.

Rename it to: 

``` 
credentials.json
```

Place it in the project folder.

---

# Configuration

Open the script and edit the settings section.

## Whitelist Domains (Never Delete)

Add domains you **never want touched**.

Example:

```
WHITELIST_DOMAINS = [
    "unsw.edu.au",
    "convera.com"
]
```

## Account Domains (Do Not Block)

Services you use but still send promotions.

The script will:

* delete old promotions
* unsubscribe

but **not block future emails**.

Example:

```
ACCOUNT_DOMAINS = [
    "amazon.in",
    "linkedin.com",
    "github.com"
]
```

## Email Age Filter

Only process emails older than a certain number of days.

```
OLDER_THAN_DAYS = 7
```

This prevents deleting recent emails.

## Safety Mode (Highly Recommended)

Dry-run mode lets you preview actions without deleting anything.

```
DRY_RUN = True
```

When you're confident everything works:

```
DRY_RUN = False
```

---

# Running the Script

Run:

```bash
python gmail_cleaner.py
```

The first time you run it:

1. A browser window will open
2. Sign into your Gmail account
3. Approve access

The script will then start cleaning promotional emails.

---

# Example Output

```
===== Gmail Cleaner Started =====

Found 42 candidate promotional emails

Sender: offers@newsletter.com
   Unsubscribed
   Deleting past emails
   Future emails blocked

Sender: admin@unsw.edu.au
   >>> SKIPPED (WHITELIST PROTECTED)

===== Finished =====
```

---

# Disclaimer

Use this script at your own risk.
Always test in dry-run mode before running the full cleanup.
