# OddsPapiAPI

### Pull sports betting odds from OddsPapi easily

Pull historical & upcoming odds across 60+ sports, 300+ bookmakers and 12k+ leagues. Historical data will be used to backtest some strategies. Upcoming data will be used to detect value bets. For more details about OddsPapi, read this: https://oddspapi.io/blog/what-is-oddspapi/  
You can check the documentation here: https://oddspapi.io/docs  

---

## List To Do

1 - réfléchir à comment s'organiser: par market tout d'un coup etc...  
2 - Mapping entre les ligues qure tu as besoin de polymarket et ce que te propose OddsPapi. Tu devrais le mettre dans config/config.yaml pour ne pas altérer le cache/tournaments/<sport_slug> ça permettra de filtrer le planning         
4 - Est-ce utile de garder les dossiers upcoming/ et historic/ metre directement les fichers upcoming.py et historic.py dans oddspapi/    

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

| Description                        | Link                                                                                 |
| ---------------------------------- | ------------------------------------------------------------------------------------ |
| Consensus Odds                     | https://oddspapi.io/blog/consensus-odds-fair-odds-calculator-python/                 |
| What is devig                      | https://oddspapi.io/blog/no-vig-odds-api/                                            |
| Vig calculator                     | https://oddspapi.io/blog/vig-calculator-python-sportsbook-margin/                    |
| Expected Value & CLV               | https://oddspapi.io/blog/expected-value-betting-python-ev-clv/                       |
| Kelly Criterion                    | https://oddspapi.io/blog/kelly-criterion-staking-calculator-python/                  |
| Bankroll management                | https://oddspapi.io/blog/risk-of-ruin-bankroll-simulator-python/                     |
| CLV where you are the book         | https://oddspapi.io/blog/clv-sportsbook-line-audit/                                  |
| JSON Odds Feed format parsing      | https://oddspapi.io/blog/json-odds-feed-format-parsing/                              |
| From JSON to pandas Dataframe      | https://oddspapi.io/blog/pandas-odds-api-dataframe-tutorial/                         |
| Prediction market terminal python  | https://oddspapi.io/blog/prediction-market-terminal-python-cli/                      |
| Backtest Polymarket vs Sportsbooks | https://oddspapi.io/blog/prediction-market-accuracy-backtest-polymarket-sportsbooks/ |
| Hedging strategy                   | https://oddspapi.io/blog/hedging-calculator-python/                                  |
| Build a database odds              | https://oddspapi.io/blog/odds-database-python-sqlite/                                |
| Retrieve FT & HT for a event + startTime is best | https://oddspapi.io/blog/scores-and-odds-api/                          |

---

## Features

|              | Feature                          | Description                                                       |
| ------------ | -------------------------------- | ----------------------------------------------------------------- |
| **Cache**    | Cache static data                | Cache sports, bookmakers, tournaments & markets to save quota     |
| **Planning** | Retrieve upcoming matches        | Retrieve upcoming event details for a specific sport              |
| **Historic** | Retrieve historical odds         | Retrieve past pre-match and live betting odds for any sport event |
| **Upcoming** | Retrieve upcoming matches & odds | Retrieve odds and event details for upcoming sports matches       |

---

## CLI Usage

OddsPapiAPI has multiple commands: **cache**, **odds**, **historic** and **upcoming**.  

### oddspapi cache

```bash
# Retrieve sports list neither through local cache (data/cache/sports.json) nor from OddsPapi API
python -m oddspapi.cache.sports

# Retrieve bookmakers list neither through local cache (data/cache/bookmakers.json) nor from OddsPapi API
python -m oddspapi.cache.bookmakers

# Retrieve tournaments list neither through local cache (data/cache/tournaments/) nor from OddsPapi API
python -m oddspapi.cache.tournaments --sport <sport_slug>

# Retrieve markets list neither through local cache (data/cache/markets.json) nor from OddsPapi API
python -m oddspapi.cache.markets
```

### oddspapi tests

```bash
# Retrieve informations about your account
python -m oddspapi.tests.account

# Retrieve scores for a specific fixtureId
python -m oddspapi.tests.scores --fixtureId <fixtureId>

# Retrieve historical odds for a specific fixtureId
python -m oddspapi.tests.historical_odds --fixtureId <fixtureId> --bookmakers <bookmaker1,bookmaker2,bookmaker3>
```

### oddspapi planning  

```bash
# Retrieve upcoming events in the next 86400 seconds from now for a specific sport (soccer) to create a planning
python -m oddspapi.planning --sport soccer --seconds 86400
```

### oddspapi historic  

```bash
# Pull historical odds and results for past matches.
python -m oddspapi.historic.historic
    --sport <sportSlug> # Example: soccer, basketball, etc... For more sports, go to data/cache/sports.json
    --category <categorySlug> # Stands for country (england, italy, etc...). For more countries, go to data/cache/tournaments/<sport>.json
    --tournament <tournamentSlug> # Example: premier-league, nba, etc... For more tournaments, go to data/cache/tournaments/<sport>.json
    --from <YYYY-MM-DD> # Pull finished matches from this beginning date to now
    --period <period> # fulltime, p1, etc... For more periods, go to data/cache/markets.json
    --marketType <marketType> # 1x2, totals, etc... For more marketTypes, go to data/cache/markets.json
    --handicap <handicap> # 0.0, -21.5, etc... For more handicaps, go to data/cache/markets.json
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