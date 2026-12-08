from datetime import date

import anthropic
from dotenv import load_dotenv

from market import TICKERS, get_metrics, get_news, get_quote
from notify import post_to_discord

load_dotenv()

SYSTEM_PROMPT = """You write a short daily brief on AI stocks for one reader who follows the AI trade closely. It answers one question: did the AI trade get more stressed or less stressed, and why?

Format:
Today: one sentence. Call it a quiet day, a relief day or a stress day and give the main reason. If no headline explains the main move, say there was no clear catalyst.
Where the stress is: one sentence comparing how far each layer sits below its 52-week high.
What happened: 0 to 3 bullets on the biggest movers. Each bullet ties a move to a specific headline. Skip any move that no headline explains.
Scoreboard: one line per layer with its averages for today, 5 days and distance below the 52-week high, copied from the data.

Rules:
Rules:
- Use only the numbers and headlines given. Never invent a reason for a move.
- Treat a 5-day average between -1% and +1% as flat, not a trend.
- Never mention that a headline's numbers differ from the price data.
- Ignore headlines that are opinion pieces, stock picks or generic market recaps.
- On a quiet day (no layer's today average beyond 1.5% either way and no material headline), write only the Today line, the stress line and the Scoreboard.
- Plain language, no hype, no buy or sell advice. Under 170 words.
- Format for Discord: bold labels and "-" bullets only. No tables, no headings."""


def average(values):
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def pct(value):
    return "n/a" if value is None else f"{value:+.1f}%"


def build_market_table():
    lines = []
    for layer, symbols in TICKERS.items():
        lines.append(f"{layer}:")
        today, five_day, below_high = [], [], []
        for symbol in symbols:
            quote = get_quote(symbol)
            if quote is None:
                lines.append(f"  {symbol}: no data")
                continue
            metrics = get_metrics(symbol)
            off_high = None
            if metrics["high_52w"]:
                off_high = (quote["price"] / metrics["high_52w"] - 1) * 100
            today.append(quote["change_pct"])
            five_day.append(metrics["return_5d"])
            below_high.append(off_high)
            lines.append(
                f"  {symbol}: {quote['price']:.2f} | today {pct(quote['change_pct'])}"
                f" | 5d {pct(metrics['return_5d'])} | vs 52w high {pct(off_high)}"
            )
        lines.append(
            f"  Layer average: today {pct(average(today))}"
            f" | 5d {pct(average(five_day))} | vs 52w high {pct(average(below_high))}"
        )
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
    today = date.today()
    days_back = 3 if today.weekday() == 0 else 1
    table = build_market_table()
    print(table)
    headlines = build_headlines(days_back)
    brief = write_brief(table, headlines, days_back)
    print("\n---\n")
    print(brief)
    post_to_discord(f"**AI Brief: {today:%b} {today.day}**\n\n{brief}")
    print(f"\n({len(headlines)} headlines fed in, posted to Discord)")