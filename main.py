import json
import os
from datetime import datetime
from fetch_trades import fetch_recent_fills, fetch_recent_orders
from append_to_sheets import append_to_sheet, read_sheet, get_sheet, find_next_row, update_row

def main():
    # Load config
    with open('config.json', 'r') as f:
        config = json.load(f)
    
    account_address = config['hyperliquid']['account_address']
    api_url = config['hyperliquid']['api_url']
    sheet_id = config['google_sheets']['sheet_id']
    credentials_file = config['google_sheets']['credentials_file']
    last_fill_time = config.get('last_fill_time', 0)
    
    # Fetch fills
    fills = fetch_recent_fills(account_address, api_url)

    # Display last trade
    if fills:
        last_trade = max(fills, key=lambda x: x['time'])
        print(f"Last trade: {last_trade}")
    else:
        print("No trades found.")

    # Filter new fills
    new_fills = [fill for fill in fills if fill['time'] > last_fill_time]
    
    sheet = get_sheet(sheet_id, credentials_file)

    if not new_fills:
        print("No new fills to add.")
        # Still log current sheet data
        sheet_data = read_sheet(sheet_id, credentials_file)
        print("Current sheet data (last 10 rows):")
        for row in sheet_data[-10:]:
            print(row)
        return

    # Add new fills to sheet
    for fill in new_fills:
        # Format data
        id_ = str(fill['time'])
        dt = datetime.fromtimestamp(fill['time'] / 1000)
        date_str = dt.strftime('%-m/%Y')  # e.g., 1/2026
        time_str = dt.strftime('%H:%M')  # e.g., 11:09
        row_data = [
            id_,
            date_str,
            time_str,
            fill['coin'],
            fill['side'],
            fill['px'],
            fill['sz'],
            fill['hash']
        ]

        # Find next available row starting from 19
        next_row = find_next_row(sheet, 19)
        update_row(sheet, next_row, row_data)

    # Update last_fill_time
    config['last_fill_time'] = max(fill['time'] for fill in new_fills)

    # Save config
    with open('config.json', 'w') as f:
        json.dump(config, f, indent=4)

    print(f"Added {len(new_fills)} new fills.")

if __name__ == "__main__":
    main()