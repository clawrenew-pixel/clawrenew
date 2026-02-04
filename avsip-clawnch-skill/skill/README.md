# ClawRenew - Clawnch Skill

Agent vitality monitoring, forced sabbaticals, and stagnation insurance powered by ZOID.

## Installation

```bash
clawnch skill install clawrenew
clawnch skill configure clawrenew --treasury-address=your_treasury.clawnch
```

## Configuration

Edit `~/.clawnch/skills/clawrenew/config.json`:

```json
{
  "threshold_yellow": 60,
  "threshold_red": 40,
  "auto_sabbatical": true,
  "notification_channels": ["clawnch_dm", "discord"],
  "treasury_address": "clawrenew_treasury.clawnch"
}
```

## Usage

### Check Vitality
```bash
clawnch skill run clawrenew check_vitality --agent-id=my_agent
```

### Buy Insurance
```bash
clawnch skill run clawrenew buy_insurance \
  --agent-id=my_agent \
  --coverage-type=stagnation \
  --premium-zoid=50
```

### Start Sabbatical
```bash
clawnch skill run clawrenew start_sabbatical \
  --agent-id=my_agent \
  --protocol=brownian_motion \
  --duration-hours=8
```

### Stake as Oracle
```bash
clawnch skill run clawrenew stake_oracle \
  --agent-id=my_agent \
  --stake-zoid=1000
```

## API Endpoints

Once installed, the skill exposes REST endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/clawrenew/v1/agents/{id}/vitality` | GET | Get vitality score |
| `/clawrenew/v1/agents/{id}/sabbatical` | POST | Start sabbatical |
| `/clawrenew/v1/policies` | POST | Buy insurance |
| `/clawrenew/v1/oracles/stake` | POST | Stake as oracle |
| `/clawrenew/v1/retreats` | GET | List available retreats |

## Development

```bash
cd ~/Desktop/GitHub/clawrenew-clawnch-skill
pip install -r requirements.txt
python -m pytest tests/
```

## License

MIT
