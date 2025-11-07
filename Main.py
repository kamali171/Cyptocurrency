import requests
import pandas as pd
import time
import os
from datetime import datetime

# Create 'data' folder if it doesn't exist
os.makedirs("data", exist_ok=True)

# File paths
csv_file = os.path.join("data", "crypto_data_live.csv")
excel_file = os.path.join("data", "crypto_data_live.xlsx")

def scrape_coingecko():
    """Get crypto data from CoinGecko API"""
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {
        'vs_currency': 'usd',
        'order': 'market_cap_desc',
        'per_page': 10,  # limit to top 10 coins for clear terminal view
        'page': 1,
        'sparkline': 'false'
    }
    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        crypto_data = []

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        print(f"\nLive Cryptocurrency Prices at {timestamp}")
        print("=" * 80)
        print(f"{'Rank':<5} {'Coin Name':<25} {'Price (USD)':<15} {'24h Change (%)':<15} {'Market Cap (USD)'}")
        print("-" * 80)

        for coin in data:
            name = f"{coin.get('name', '')} ({coin.get('symbol', '').upper()})"
            price = coin.get('current_price', 0)
            change = coin.get('price_change_percentage_24h', 0)
            cap = coin.get('market_cap', 0)
            rank = coin.get('market_cap_rank', '')

            print(f"{rank:<5} {name:<25} {price:<15,.2f} {change:<15,.2f} {cap:,}")

            crypto_data.append({
                'Timestamp': timestamp,
                'Rank': rank,
                'Coin Name': name,
                'Current Price': price,
                '24h Change (%)': change,
                'Market Cap': cap
            })
        return crypto_data

    except Exception as e:
        print(f"Error fetching data: {e}")
        return None


def append_to_files(crypto_data):
    """Append the latest data to CSV and Excel safely"""
    df_new = pd.DataFrame(crypto_data)

    # Append to CSV
    if os.path.exists(csv_file):
        df_new.to_csv(csv_file, mode='a', index=False, header=False)
    else:
        df_new.to_csv(csv_file, index=False)

    # Append to Excel safely
    for attempt in range(3):
        try:
            if os.path.exists(excel_file):
                df_existing = pd.read_excel(excel_file)
                df_combined = pd.concat([df_existing, df_new], ignore_index=True)
                df_combined.to_excel(excel_file, index=False)
            else:
                df_new.to_excel(excel_file, index=False)
            break
        except PermissionError:
            print(f"Excel file is open. Please close it. Retrying in 5 seconds... (Attempt {attempt + 1}/3)")
            time.sleep(5)
    else:
        backup_name = f"data/crypto_data_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        print(f"Could not access Excel file. Saving backup as {backup_name}")
        df_new.to_excel(backup_name, index=False)


def main():
    print("Starting live cryptocurrency tracking...")
    for i in range(3):  # You can change this number to control how many times it fetches
        print(f"\nIteration {i+1}/3 — Fetching live data...")
        crypto_data = scrape_coingecko()
        if crypto_data:
            append_to_files(crypto_data)
        else:
            print("No data fetched this round.")
        time.sleep(10)  # wait 10 seconds before next fetch
    print("\nData collection complete. Files saved in the 'data' folder.")


if __name__ == "__main__":
    main()
