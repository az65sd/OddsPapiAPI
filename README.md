# OddsPapiAPI

### Fetch sports betting odds from OddsPapi easily

Fetch historical & upcoming odds across 60+ sports, 300+ bookmakers and 12k+ leagues. Historical data will be used to backtest some strategies. Upcoming data will be used to detect value bets.  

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

---

## Features

|              | Feature                | Description                                                 |
| ------------ | ---------------------- | ----------------------------------------------------------- |
| **Historic** | Fetch historical odds  | Retrieve past odds and match results for any sport event    |
| **Upcoming** | Fetch upcoming matches | Retrieve odds and event details for upcoming sports matches |

---

## CLI Usage

OddsPapiAPI has two commands: **historic** and **upcoming**.  

### oddspapi historic

Fetch historical odds and results for past matches.  

```bash
bla bla bla
```

### oddspapi upcoming

Fetch odds for upcoming matches.  

```bash
bla bla bla
```