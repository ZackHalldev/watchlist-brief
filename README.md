# watchlist-brief

A daily brief on the AI sector, posted to Discord before the market opens.

Every weekday at 7:47am ET, a GitHub Actions job pulls prices, trend data and headlines for the 15 stocks at the center of the AI trade. Claude writes a short brief on whether the AI trade got more or less stressed and why, then it lands in a Discord channel.

![Sample brief](docs/sample-brief.png)

## What it tracks

| Layer | Tickers |
|---|---|
| Chips | NVDA, AMD, AVGO, TSM, MU |
| AI cloud | CRWV, NBIS, IREN, ORCL |
| Big tech | MSFT, GOOGL, AMZN, META |
| AI companies | PLTR, ANT |

Edit `TICKERS` in `market.py` to change the list.

## How it works

1. `market.py` pulls quotes, 5-day returns, 52-week highs and company news from Finnhub, and filters out listicle headlines.
2. `brief.py` calculates layer averages and distance from the 52-week high, then sends the numbers and headlines to Claude Haiku 5.5 with a fixed format and rules: no invented reasons, no advice, and a short version on quiet days.
3. `notify.py` posts the brief to a Discord webhook.
4. `.github/workflows/brief.yml` runs it every weekday.

All math happens in Python. Claude only writes.

## Run it locally

```
git clone https://github.com/ZackHalldev/watchlist-brief.git
cd watchlist-brief
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

On macOS or Linux, activate with `source .venv/bin/activate` instead.

Copy `.env.example` to `.env` and fill in:

- `ANTHROPIC_API_KEY`: from the Claude Console
- `FINNHUB_API_KEY`: free key from finnhub.io
- `DISCORD_WEBHOOK_URL`: Discord channel settings → Integrations → Webhooks

Then run `python brief.py`.

To run it on a schedule, add the same three values as repository secrets under Settings → Secrets and variables → Actions.

## Cost

Under a cent per run on Haiku 5.5. Finnhub's free tier covers the data.

## Limitations

- News is pulled per ticker, so market-wide stories (like news about private companies such as OpenAI) get missed.
- Finnhub's 52-week high for TSM doesn't match the US listing, so it's skipped.
- Finnhub's free data is US-only and for personal use.
- GitHub disables scheduled workflows in public repos after 60 days without activity.

## Roadmap

- Compare against previous briefs to track trends over time
- Give Claude web search to find market-wide catalysts
- Replace the stored API key with identity federation in Actions

Personal project, not investment advice.