import os

import requests
from dotenv import load_dotenv

load_dotenv()

TICKERS = {
    "Chips": ["NVDA", "AMD", "AVGO", "TSM", "MU"],
    "AI cloud": ["CRWV", "NBIS", "IREN", "ORCL"],
    "Big tech": ["MSFT", "GOOGL", "AMZN", "META"],
    "AI companies": ["PLTR", "ANT"],
}


def get_quote(symbol):
    response = requests.get(
        "https://finnhub.io/api/v1/quote",
        params={"symbol": symbol, "token": os.environ["FINNHUB_API_KEY"]},
        timeout=10,
    )
    response.raise_for_status()
    data = response.json()
    if not data.get("c"):
        return None
    return {"symbol": symbol, "price": data["c"], "change_pct": data["dp"]}


if __name__ == "__main__":
    for layer, symbols in TICKERS.items():
        print(f"\n{layer}")
        for symbol in symbols:
            quote = get_quote(symbol)
            if quote is None:
                print(f"  {symbol:<6} no data")
                continue
            print(f"  {symbol:<6} {quote['price']:>9.2f}  {quote['change_pct']:+.2f}%")