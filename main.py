import json
import os
from datetime import datetime
from fetch_trades import fetch_recent_fills, fetch_recent_orders
from append_to_sheets import append_to_sheet, read_sheet, get_sheet, find_next_row_and_id, update_row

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

    # Group fills by coin to combine entry and exit into one trade
    from collections import defaultdict
    trades = defaultdict(list)
    for fill in new_fills:
        trades[fill['coin']].append(fill)



    # Add one row per trade
    trade_list = list(trades.items())
    for idx, (oid, fills_in_trade) in enumerate(trade_list):
        # Sort fills by time
        fills_in_trade.sort(key=lambda x: x['time'])
        entry_fill = fills_in_trade[0]  # First fill as entry
        exit_fill = fills_in_trade[-1] if len(fills_in_trade) > 1 else entry_fill  # Last as exit
        final_pnl = exit_fill.get('closedPnl', '0')

        # Use entry details, but final P&L
        fill = entry_fill.copy()
        fill['closedPnl'] = final_pnl
        fill['exit_px'] = exit_fill['px']
        # Format data
        trade_id = str(fill['time'])
        dt = datetime.fromtimestamp(fill['time'] / 1000)
        date_str = dt.strftime('%-m/%Y')  # e.g., 1/2026
        time_str = dt.strftime('%H:%M')  # e.g., 20:23
        closed_pnl = fill.get('closedPnl', '0')
        is_stop_loss = 'Close' in exit_fill.get('dir', '')
        exit_px = fill.get('exit_px', '')
        wallet_or_stop = f"{exit_px}$" if is_stop_loss else fill['hash']
        entry_order_type = 'Market' if fill.get('crossed', False) else 'Limit'
        # Calculate risk (placeholder: entry size * entry price or something)
        risk = f"{float(fill['sz']) * float(fill['px']):.2f}"  # Example: notional value, formatted to 2 decimal places
        row_data = [
            "",  # Sequential ID in A
            trade_id,  # tradeId in B
            date_str,  # Date in C
            time_str,  # Time in D
            fill['coin'],  # Coin in E
            "",  # Direction column F - leave empty
            entry_order_type,  # ENTRY ORDER TYPE in G
            fill['px'],  # Px in H
            fill['sz'],  # Sz in I
            wallet_or_stop,  # AVG exit in J
            risk,  # Risk in K
            "",  # Expected loss in L - placeholder
            closed_pnl,  # Realized loss in M - just the number
            fill['sz']  # Position size in P
        ]

        # Find next available row and ID
        next_row, next_id = find_next_row_and_id(sheet, 1)
        row_data[0] = str(next_id)  # Set ID in A
        update_row(sheet, next_row, row_data)

    # Update last_fill_time
    config['last_fill_time'] = max(fill['time'] for fill in new_fills)

    # Save config
    with open('config.json', 'w') as f:
        json.dump(config, f, indent=4)

    print(f"Added {len(trade_list)} new trades.")

if __name__ == "__main__":
    main()