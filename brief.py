from datetime import date

import anthropic
from dotenv import load_dotenv

from market import TICKERS, get_news, get_quote

load_dotenv()

SYSTEM_PROMPT = """You write a short daily brief on AI stocks for one reader who follows the AI trade closely. It answers one question: did the AI trade get more stressed or less stressed today, and why?

Format:
Today: one sentence. Call it a quiet day, a relief day or a stress day, and give the main reason.
What happened: 0 to 3 bullets. Each bullet names a ticker and ties its move to a specific headline. Skip any move that no headline explains.
Scoreboard: one line per layer with its average move, copied from the data.

Rules:
- Use only the prices and headlines given. Never invent a reason for a move.
- Ignore headlines that are opinion pieces, stock picks or generic market recaps.
- On a quiet day (no layer average beyond 1.5% either way and no material headline), write only the Today line and the Scoreboard.
- Plain language, no hype, no buy or sell advice. Under 150 words."""


def build_market_table():
    lines = []
    for layer, symbols in TICKERS.items():
        lines.append(f"{layer}:")
        changes = []
        for symbol in symbols:
            quote = get_quote(symbol)
            if quote is None:
                lines.append(f"  {symbol}: no data")
                continue
            changes.append(quote["change_pct"])
            lines.append(f"  {symbol}: {quote['price']:.2f} ({quote['change_pct']:+.2f}%)")
        if changes:
            lines.append(f"  Layer average: {sum(changes) / len(changes):+.2f}%")
    return "\n".join(lines)


def build_headlines(days_back):
    seen = set()
    lines = []
    for symbols in TICKERS.values():
        for symbol in symbols:
            for item in get_news(symbol, days_back):
                if item["headline"] in seen:
                    continue
                seen.add(item["headline"])
                lines.append(f"[{symbol}] {item['headline']} ({item['source']})")
    return lines


def write_brief(market_table, headlines, days_back):
    news = "\n".join(headlines) if headlines else "No headlines."
    client = anthropic.Anthropic()
    message = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": (
                f"Date: {date.today()}\n\n"
                f"PRICES\n{market_table}\n\n"
                f"HEADLINES (last {days_back} day(s))\n{news}"
            ),
        }],
    )
    text = "".join(block.text for block in message.content if block.type == "text")
    if not text:
        raise RuntimeError(f"Claude returned no text (stop_reason: {message.stop_reason})")
    return text

if __name__ == "__main__":
    days_back = 3 if date.today().weekday() == 0 else 1
    table = build_market_table()
    headlines = build_headlines(days_back)
    print(write_brief(table, headlines, days_back))
    print(f"\n({len(headlines)} headlines fed in)")