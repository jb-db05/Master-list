"""Universe of the master-list screen, built from the master-list workbook, and the weekly Bloomberg template.

python -m masterlist.universe            -> data/universe_masterlist.csv
python -m masterlist.universe --template -> also output/masterlist_templates/Bloomberg_template_MasterList_weekly.xlsx

Names, zone, country, sector, industry, satellite and Focus List flags come from the master list itself, not from
Bloomberg. Benchmark by the list's Zone column (not by listing): United States and Canada → S&P 500; Europe ex-CH →
Stoxx 600; Switzerland → SPI price index (SPIX, total-return SPI as fallback); Japan, Developed Pacific and emerging Asia
→ MSCI AC Asia Pacific; emerging markets outside Asia → MSCI Emerging Markets. Each stock is pulled in its benchmark's
currency, price return (ordinary dividends not added back), weekly closes.
"""
from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import pandas as pd

from .io.template import build_template

MASTER_LIST = Path("data/masterlist/New_process_Master_List_Top800.xlsx")
UNIVERSE = Path("data/universe_masterlist.csv")
ADDITIONS = Path("data/masterlist/focus_additions.csv")     # Focus List names outside the master list
TEMPLATE = Path("output/masterlist_templates/Bloomberg_template_MasterList_weekly.xlsx")
TICKER_FIX = {"ETISALATUH Equity": "ETISALAT UH Equity", "GFNORTEOMM Equity": "GFNORTEO MM Equity"}
ASIA_EM = {"China", "India", "Indonesia", "South Korea", "Taiwan", "Thailand", "Malaysia", "Philippines", "Vietnam", "Hong Kong"}
# benchmark: ticker, name, currency, template file group
BENCH = {"SPX Index": ("S&P 500", "USD", "US_Canada"), "SXXP Index": ("Stoxx 600", "EUR", "Europe"),
         "SPIX Index": ("SPI", "CHF", "Switzerland"), "MXAP Index": ("MSCI AC Asia Pacific", "USD", "Asia_EM"),
         "MXEF Index": ("MSCI Emerging Markets", "USD", "Asia_EM")}
BENCH_ROWS = [("SPX Index", "S&P 500 (price index)"), ("SXXP Index", "Stoxx 600 (price index)"),
              ("SPIX Index", "SPI price index (ticker to confirm)"), ("SPI Index", "SPI total return (fallback if the price index is empty)"),
              ("MXAP Index", "MSCI AC Asia Pacific (price index)"), ("MXEF Index", "MSCI Emerging Markets (price index)")]
COLUMNS = ["ticker", "name", "asset_class", "group", "benchmark", "decimals", "support", "resistance", "levels_asof", "badge",
           "badge_asof", "standing_position", "override_reason", "currency", "file", "zone", "country", "sector", "industry",
           "satellite", "focus", "bench_name", "price_return", "periodicity"]


def benchmark_of(zone: str, country: str) -> str:
    if zone in ("United States", "Canada"):
        return "SPX Index"
    if zone == "Europe ex-CH":
        return "SXXP Index"
    if zone == "Switzerland":
        return "SPIX Index"
    if zone in ("Japan", "Developed Pacific"):
        return "MXAP Index"
    if zone == "Emerging Markets":
        return "MXAP Index" if country in ASIA_EM else "MXEF Index"
    raise ValueError(f"zone without a benchmark: {zone!r}")       # never guess a benchmark


def build_universe(master_list: Path = MASTER_LIST) -> pd.DataFrame:
    ml = pd.read_excel(master_list)
    rows = []
    for t, name in BENCH_ROWS:
        bn, cur, grp = BENCH.get(t, BENCH["SPIX Index"])
        rows.append(dict(ticker=t, name=name, asset_class="index", group="Benchmarks", decimals=1, currency=cur, file=grp,
                         bench_name=bn, price_return="Y", periodicity="W"))
    for r in ml.to_dict("records"):
        t = str(r["Ticker"]).strip()
        t = TICKER_FIX.get(t, t)
        zone, country = str(r["Zone"]).strip(), str(r["Country"]).strip().title()
        b = benchmark_of(zone, country)
        bn, cur, grp = BENCH[b]
        rows.append(dict(ticker=t, name=str(r["Name"]).strip().title(), asset_class="equity", group=zone, benchmark=b, decimals=1,
                         currency=cur, file=grp, zone=zone, country=country, sector=r["Sector"], industry=r["Industry"],
                         satellite=r["In satellite"], focus=r["In Focus List"], bench_name=bn, price_return="Y", periodicity="W"))
    return pd.DataFrame(rows).reindex(columns=COLUMNS)


def build_weekly_template(universe: pd.DataFrame, out: Path = TEMPLATE, start: date = date(2019, 1, 1), end: date | None = None) -> Path:
    """One workbook, weekly closes; the Focus List additions are appended when their file exists."""
    u = universe.fillna("")
    if ADDITIONS.exists():
        add = pd.read_csv(ADDITIONS).fillna("")
        u = pd.concat([u, add[~add.ticker.isin(u.ticker)].reindex(columns=u.columns, fill_value="")], ignore_index=True).fillna("")
    return build_template(u, out, start, end or date.today())


if __name__ == "__main__":
    u = build_universe()
    UNIVERSE.parent.mkdir(parents=True, exist_ok=True)
    u.to_csv(UNIVERSE, index=False)
    print(f"written: {UNIVERSE} – {len(u)} lines ({(u.asset_class == 'equity').sum()} stocks)")
    if "--template" in sys.argv:
        print("template:", build_weekly_template(u))
