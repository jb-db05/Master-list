# Master-list

Syz Research – **Master List Technical Screen**: the ~800 stocks of the Syz equity master list read with the trend engine on weekly closes (40-week and 10-week averages, swing levels, relative trend against the zone benchmark), in one HTML page with two workspaces (Master list screen and short list; Focus List decisions, breakdown against the MSCI ACWI and optimiser).

```bash
pip install -e .[dev]
python -m masterlist.universe --template   # universe + weekly Bloomberg workbook
python -m masterlist.report.screen         # the page, from the filled workbook in data/prices_masterlist/
pytest
```

Data (`data/`) and outputs (`output/`) stay local. Rules and decisions: see `CLAUDE.md`.
