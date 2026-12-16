# OddsPapiAPI

### Pull sports betting odds from OddsPapi easily

Pull historical & upcoming odds across 60+ sports, 300+ bookmakers and 12k+ leagues. Historical data will be used to backtest some strategies. Upcoming data will be used to detect value bets. For more details about OddsPapi, read this: https://oddspapi.io/blog/what-is-oddspapi/  
You can check the documentation here: https://oddspapi.io/docs  

---

## List To Do

---

## Quick Start

```bash
# Clone repository
git clone https://github.com/az65sd/OddsPapiAPI.git && cd OddsPapiAPI

# Create virtual environment
python3 -m venv .venv

# Activate venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

Now, sign in into your OddsPapi account and copy your personal API Key. Your .env file should looks like:  
```bash
ODDSPAPI_API_KEY=<API_KEY>  
ODDSPAPI_BASE_URL=https://api.oddspapi.io/v4
```

---

## Tutorials

| Description                       | Link                                                            |
| --------------------------------- | --------------------------------------------------------------- |
| Prediction market terminal python | https://oddspapi.io/blog/prediction-market-terminal-python-cli/ |

---

## Features

|              | Feature               | Description                                                   |
| ------------ | --------------------- | ------------------------------------------------------------- |
| **Cache**    | Cache static data     | Cache sports, bookmakers, tournaments & markets to save quota |
| **Historic** | Pull historical odds  | Pull past pre-match and live betting odds for any sport event |
| **Upcoming** | Pull upcoming matches | Pull odds and event details for upcoming sports matches       |

---

## CLI Usage

OddsPapiAPI has multiple commands: **cache**, **historic** and **upcoming**.  

### oddspapi cache

```bash
# Retrieve informations about your account
python -m oddspapi.account

# Retrieve sports list neither through local cache (data/cache/sports.json) nor from OddsPapi API
python -m oddspapi.cache.sports

# Retrieve bookmakers list neither through local cache (data/cache/bookmakersjson) nor from OddsPapi API
python -m oddspapi.cache.bookmakers

# Retrieve tournaments list neither through local cache (data/cache/tournaments/) nor from OddsPapi API
python -m oddspapi.cache.tournaments --sport <sport_slug>
```

### oddspapi historic  

```bash
# Pull historical odds and results for past matches (pre-match and live).
bla bla bla
```

### oddspapi upcoming  

```bash
# Pull odds for upcoming matches.
bla bla bla
```

---

## Notes

1 - parallel call is not possible, it will create a 429 error: https://oddspapi.io/docs/errors  
2 - add into config rate limit for each endpoint and use **retryMs**: https://oddspapi.io/docs/errors  
3 - You will need data freshness. For more details: https://oddspapi.io/docs/data-freshness  