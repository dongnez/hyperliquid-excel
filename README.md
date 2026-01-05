# Hyperliquid Trades to Google Sheets

This script fetches new trades (fills) from your Hyperliquid account and appends them to a Google Sheet.

## Setup

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Configure `config.json`:
   - `hyperliquid.account_address`: Your Hyperliquid account address.
   - `hyperliquid.api_url`: API URL (default is mainnet).
   - `google_sheets.sheet_id`: ID of your Google Sheet (from the URL).
   - `google_sheets.credentials_file`: Path to your Google service account credentials JSON file.

3. Set up Google Sheets API:
   - Create a Google Cloud project.
   - Enable Google Sheets API.
   - Create a service account and download the credentials JSON file.
   - Share your Google Sheet with the service account email.
   - Place the credentials file in the project directory (default: `credentials.json`).

4. Run the script after each trade:
   ```
   ./run.sh
   ```

## Google Set up

The script appends rows with: Time, Coin, Side, Price, Size, Hash.

Ensure your sheet has headers in the first row.


To obtain the Google service account credentials JSON file:

1. Go to the [Google Cloud Console](https://console.cloud.google.com/).

2. Create a new project or select an existing one.

3. Enable the Google Sheets API:
   - In the left sidebar, go to "APIs & Services" > "Library".
   - Search for "Google Sheets API" and enable it.

4. Create a service account:
   - Go to "APIs & Services" > "Credentials".
   - Click "Create Credentials" > "Service Account".
   - Fill in the service account name (e.g., "hyperliquid-sheet"), then click "Create and Continue".
   - Skip the optional steps and click "Done".

5. Generate a key:
   - In the "Credentials" page, find your new service account.
   - Click the three dots under "Actions" > "Manage keys".
   - Click "Add Key" > "Create new key" > Select "JSON" > "Create".
   - The JSON file will download automatically—save it as `credentials.json` in your project directory.

6. Share your Google Sheet with the service account:
   - Open your Google Sheet.
   - Click "Share" and enter the service account's email (found in the JSON file under "client_email").
   - Grant "Editor" access.

This file contains your private key—keep it secure and never commit it to version control.
