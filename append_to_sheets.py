import gspread
from google.oauth2.service_account import Credentials

def get_sheet(sheet_id, credentials_file='credentials.json'):
    """Get the Google Sheet object."""
    scopes = ['https://www.googleapis.com/auth/spreadsheets']
    creds = Credentials.from_service_account_file(credentials_file, scopes=scopes)
    client = gspread.authorize(creds)
    sheet = client.open_by_key(sheet_id).sheet1  # Assuming first sheet
    return sheet

def append_to_sheet(sheet_id, data, credentials_file='credentials.json'):
    """Append data to Google Sheet."""
    sheet = get_sheet(sheet_id, credentials_file)
    # Append each row
    for row in data:
        sheet.append_row(row)
    print(f"Appended {len(data)} rows to sheet.")

def read_sheet(sheet_id, credentials_file='credentials.json'):
    """Read all data from Google Sheet."""
    sheet = get_sheet(sheet_id, credentials_file)
    # Get all values
    data = sheet.get_all_values()
    return data

def find_next_row_and_id(sheet, start_row=1):
    """Find the next available row where A has number and B-D are empty."""
    data = sheet.get_all_values()
    for i in range(start_row - 1, len(data)):  # 0-based
        row = data[i]
        if len(row) > 0 and row[0].strip().isdigit():  # A has number
            if len(row) < 4 or (not row[1].strip() and not row[2].strip() and not row[3].strip()):  # B,C,D empty
                next_id = int(row[0])  # Use the number in A
                return i + 1, next_id  # 1-based row
    # Fallback
    max_id = 0
    for row in data:
        if row and row[0].strip().isdigit():
            try:
                max_id = max(max_id, int(row[0]))
            except ValueError:
                pass
    return len(data) + 1, max_id + 1

def update_row(sheet, row_num, data):
    """Update a specific row with data."""
    if not data:
        return
    start_col = 'A'
    end_col = chr(ord('A') + len(data) - 1)
    range_str = f'{start_col}{row_num}:{end_col}{row_num}'
    sheet.update(range_str, [data])
    print(f"Updated row {row_num} with: {data}")

if __name__ == "__main__":
    import json
    with open('config.json', 'r') as f:
        config = json.load(f)

    # Example data
    data = [['Time', 'Coin', 'Side', 'Px', 'Sz', 'Hash']]
    append_to_sheet(config['google_sheets']['sheet_id'], data, config['google_sheets']['credentials_file'])

    # Read and print
    sheet_data = read_sheet(config['google_sheets']['sheet_id'], config['google_sheets']['credentials_file'])
    print("Sheet data:")
    for row in sheet_data:
        print(row)
