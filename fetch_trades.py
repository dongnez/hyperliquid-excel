import json
import time
from hyperliquid.info import Info
from hyperliquid.utils import constants

def fetch_recent_fills(account_address, api_url=constants.MAINNET_API_URL):
    """Fetch recent fills for the account (last 24 hours)."""
    info = Info(api_url, skip_ws=True)
    # Get fills from last 24 hours
    start_time = int(time.time() * 1000) - 86400000  # 24 hours ago
    fills = info.user_fills_by_time(account_address, start_time)
    return fills

def fetch_recent_orders(account_address, api_url=constants.MAINNET_API_URL):
    """Fetch recent historical orders for the account."""
    info = Info(api_url, skip_ws=True)
    orders = info.historical_orders(account_address)
    return orders

if __name__ == "__main__":
    with open('config.json', 'r') as f:
        config = json.load(f)
    
    fills = fetch_recent_fills(config['hyperliquid']['account_address'], config['hyperliquid']['api_url'])
    print(json.dumps(fills, indent=2))