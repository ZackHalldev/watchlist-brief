import os
from datetime import date, timedelta

import requests
from dotenv import load_dotenv

load_dotenv()

TICKERS = {
    "Chips": ["NVDA", "AMD", "AVGO", "TSM", "MU"],
    "AI cloud": ["CRWV", "NBIS", "IREN", "ORCL"],
    "Big tech": ["MSFT", "GOOGL", "AMZN", "META"],
    "AI companies": ["PLTR", "ANT"],
}

JUNK_PHRASES = [
    "stocks to buy", "stock to buy", "should you", "better buy",
    "prediction:", "millionaire", "no-brainer", "forever",
]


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


def get_news(symbol, days_back=1, limit=5):
    today = date.today()
    response = requests.get(
        "https://finnhub.io/api/v1/company-news",
        params={
            "symbol": symbol,
            "from": (today - timedelta(days=days_back)).isoformat(),
            "to": today.isoformat(),
            "token": os.environ["FINNHUB_API_KEY"],
        },
        timeout=10,
    )
    response.raise_for_status()
    articles = sorted(response.json(), key=lambda a: a["datetime"], reverse=True)
    headlines = []
    for article in articles:
        headline = article["headline"].strip()
        if not headline or any(p in headline.lower() for p in JUNK_PHRASES):
            continue
        headlines.append({"headline": headline, "source": article["source"]})
        if len(headlines) == limit:
            break
    return headlines


if __name__ == "__main__":
    for layer, symbols in TICKERS.items():
        print(f"\n{layer}")
        for symbol in symbols:
            quote = get_quote(symbol)
            if quote is None:
                print(f"  {symbol:<6} no data")
                continue
            print(f"  {symbol:<6} {quote['price']:>9.2f}  {quote['change_pct']:+.2f}%")