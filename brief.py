from datetime import date

import anthropic
from dotenv import load_dotenv

from market import TICKERS, get_quote

load_dotenv()

SYSTEM_PROMPT = """You write a short daily brief on a watchlist of AI stocks, grouped by layer of the AI stack.

Rules:
- Open with one sentence on the overall picture.
- Then one short line per layer: how it moved and its biggest mover.
- Point out when layers move in different directions.
- Use only the numbers given. You have no news, so don't guess why anything moved.
- Under 150 words. Plain language, no hype, no buy/sell advice."""


def build_market_table():
    lines = []
    for layer, symbols in TICKERS.items():
        lines.append(f"{layer}:")
        for symbol in symbols:
            quote = get_quote(symbol)
            if quote is None:
                lines.append(f"  {symbol}: no data")
            else:
                lines.append(f"  {symbol}: {quote['price']:.2f} ({quote['change_pct']:+.2f}%)")
    return "\n".join(lines)


def write_brief(market_table):
    client = anthropic.Anthropic()
    message = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"Date: {date.today()}\n\n{market_table}"}],
    )
    return "".join(block.text for block in message.content if block.type == "text")


if __name__ == "__main__":
    table = build_market_table()
    print(table)
    print("\n---\n")
    print(write_brief(table))