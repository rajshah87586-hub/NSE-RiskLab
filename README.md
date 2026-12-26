# NSE RiskLab · Monte Carlo Portfolio Risk Analysis

A **local, live-data-first research terminal** for NSE cash-market large-cap equities. The numerical engine is dependency-free C++17; Python connects to NSE's official MCP servers and optionally Kotak Neo's official market-data SDK, serves the browser, aligns data, and invokes the compiled binary. The browser uses native Canvas charts; no CDN, Node install, public hosting or API key for NSE is required.

> **Research only.** NSE MCP intraday snapshots normally lag by 1–3 minutes; they are not tick-by-tick quotes. Kotak's read-only market-data API is optional. No order, margin, trading-session, or portfolio endpoints are implemented. A market holiday, stale quotation, or provider failure is not a zero price or a live trade. NSE MCP is informational use only; respect the [NSE terms](https://www.nseindia.in/nse-mcp).

## Quick start (Windows — recommended for your PC)

1. Extract the ZIP into a regular folder, such as `C:\\RiskLab`. Do not run it from inside the ZIP.
2. Install **Python 3.11 or 3.12**, **CMake 3.16+**, and **Visual Studio 2022 Build Tools** with the *Desktop development with C++* workload (or an existing GCC/Clang C++17 toolchain).
3. Open PowerShell or Command Prompt in the extracted `NSE-RiskLab` folder and run:

```powershell
py -3 scripts/dev.py
```

Or double-click `run.bat`. To install the optional Kotak SDK at the same time:

```powershell
py -3 scripts/dev.py --kotak
```

4. Open **http://127.0.0.1:8787** in Chrome/Edge/Firefox. The terminal must remain open.
5. Choose the assets and weights (default four, 25% each), then click **Run analysis**. The first historical download may take a few minutes because the NSE server limits each request to three months.

The first command creates a project-only virtual environment, installs the live-data dependencies, compiles C++, then starts the local server. Later launches reuse the virtual environment and build. Press Ctrl+C in the terminal to stop.

### Linux/macOS

Linux: install your distribution's C++ compiler, CMake and Python 3.11/3.12 including venv support. On macOS install Xcode Command Line Tools (`xcode-select --install`), CMake (e.g. Homebrew) and Python 3.11/3.12. Run from the extracted root:

```sh
python3 scripts/dev.py
# or
sh run.sh
# optional broker data:
python3 scripts/dev.py --kotak
```

If port 8787 is busy, run `python3 scripts/dev.py --port 8790` (Windows: `py -3 scripts/dev.py --port 8790`) and open the printed local address.

### Explicit CMake build/run commands

Windows (Developer PowerShell or a shell with Build Tools and CMake available):
```powershell
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release --parallel
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-live.txt
.\.venv\Scripts\python.exe -m pip install kotakneoapi
.\.venv\Scripts\python.exe backend\python\server.py
```

Linux/macOS:
```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release --parallel
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-live.txt
# optional:
.venv/bin/python -m pip install kotakneoapi
.venv/bin/python backend/python/server.py
```

The broker install line is optional. Run the server at the printed URL. If CMake is unavailable but GCC or Clang exists, the one-command runner uses that compiler directly.

## Live data workflow

| Source | What it does | Access |
|---|---|---|
| NSE Bhavcopy MCP | Daily closes; paginated historical windows; corporate actions | No key; internet |
| NSE CM Market MCP | Latest near-real-time equity price snapshots; provider timestamps | No key; usually 1–3 minute delay |
| Kotak Neo | Market quote snapshots; optional daily candle history | Kotak consumer key and SDK |
| User CSV | Adjusted historical close series; can be combined with live marks | Your approved data |
| Synthetic demo | Explicit deterministic sample, **never** silently substituted | No internet |

**NSE is default.** The application discovers tools via MCP Streamable HTTP, calls the historical and quote services directly, validates symbols and price dates, obtains common sessions and supplies an aligned CSV to C++. It caches successful historical downloads for one hour in memory. Quote results are not treated as historical closes. If a provider fails, the dashboard reports failure instead of silently running the synthetic sample.

**Kotak setup:** in Kotak Neo, open the Trade API dashboard, create/get the consumer key and install the SDK using the runner with `--kotak`. Select *Kotak Neo* under quote provider (and optionally historical closes), paste the key into the **local** password field, and click **Set key**. The broker documents these market-data calls as consumer-key-only, so this application does not request your MPIN or TOTP. The key stays in Python process memory (or may be supplied as the local environment variable `KOTAK_NEO_CONSUMER_KEY`); never send it in ChatGPT, commit it to Git, or include it with a project ZIP. Setting a key does not test it until the first request; submit an empty key to clear it. The API key is not passed to C++, exported JSON, or the frontend response. There is no order submission feature.

**Live revaluation:** on the first run, the dashboard calculates fractional research holdings from the configured capital, target weights and returned live prices. Each automatic refresh reuses these holdings, revalues them using new quotes, recomputes the normalized weights and reruns the risk engine. By default this runs every 60 seconds while the dashboard is visible. Kotak quote polling can be set to 5, 15, 30, 60, or 120 seconds; NSE polling is restricted to at least 60 seconds. This is snapshot polling rather than a tick stream. Edits pause the auto-run until you choose Run analysis; a failed auto refresh clearly stops refreshing until your next manual run. Clicking Run analysis rebalances the hypothetical holdings back to your configured targets; nothing is sent to a broker. Full-history refresh bypasses the history cache. A stale or unidentified price timestamp remains labeled.

**Important:** both sources are snapshots here (not a low-latency streaming terminal); even Kotak can return the latest available rather than a fresh quote, particularly when the exchange is closed. Live marks can change notional and weights. Statistical estimates remain daily-history based. History downloads may need internet access from your actual PC (workplace VPN/firewall can block the endpoints).

Official documentation:
- [NSE MCP endpoints, terms, delay and data coverage](https://www.nseindia.in/nse-mcp)
- [Kotak Neo Python SDK](https://github.com/Kotak-Neo/kotak-neo-python)
- [Kotak quotes](https://github.com/Kotak-Neo/kotak-neo-python/blob/main/docs/functions/market_data/quotes.md), [symbol lookup](https://github.com/Kotak-Neo/kotak-neo-python/blob/main/docs/functions/market_data/search_scrip.md), [daily history](https://github.com/Kotak-Neo/kotak-neo-python/blob/main/docs/functions/market_data/historical_data.md)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)

## Dashboard

- Choose up to ten large-cap NSE cash stocks and nonnegative weights (Normalize to total 100%).
- 10,000–50,000 correlated paths, default 21 trading sessions, confidence at 95% or 99%.
- **All-path canvas** renders the actual simulated paths, not a decorative line or a single forecast. Switch to a 500-path sample or 1–99%/5–95% fan bands; adjust the day slider, hover for percentiles.
- Distribution histogram supports return % or ₹ P&L, plus VaR, expected shortfall and percentile table.
- Historical and stressed pairwise correlation heatmaps; hover for annualized covariance.
- Sensitivity comparison for correlation, volatility, concentration and equal weights. Variance decomposition separates the diagonal and covariance contributions.
- Walk-forward outcomes, VaR breach markers, ES calibration comparison and model-parameter stability.
- Technical overlays: close, SMA20/50, drawdown and 20-day annualized volatility regimes.
- One-click result JSON (including all path points and matrices) or historical CSV export.

## CSV format / explicit no-network test

The bundled `data/demo_prices.csv` contains **1,040 synthetic observations** generated with known common/banking/IT factors, not captured or actual exchange prices. In a disconnected environment, compile and start the test runner:

```sh
python3 scripts/dev.py --no-install
```

Then explicitly select *Synthetic demo*. On Windows replace `python3` with `py -3`. No MCP packages are needed to run demo/CSV. To supply independently verified or corporate-action-adjusted closes, choose *Import adjusted CSV*. Header must be:

```csv
date,RELIANCE,TCS,HDFCBANK,INFY
2025-01-01,1210.2,3950.3,1690.2,1850.0
2025-01-02,1215.0,3905.1,1698.4,1863.5
```

The actual file needs at least 61 strictly increasing dates and positive numeric closes for each selected symbol. Include enough data for validation (e.g. 18–24 months), aligned for the same trading calendar. The loader does not forward-fill missing prices. Use source-adjusted prices rather than assuming all providers adjust dividends/splits.

## Source tree

```
NSE-RiskLab/
  CMakeLists.txt
  README.md
  requirements-live.txt
  run.bat
  run.sh
  backend/
    cpp/main.cpp                 C++17 computation / JSON CLI
    python/providers.py          direct NSE MCP + read-only Kotak + CSV adapters
    python/server.py             loopback HTTP, validation, C++ subprocess
  data/demo_prices.csv           synthetic data only
  web/frontend/index.html        dashboard markup
  web/frontend/style.css         responsive terminal design
  web/frontend/app.js            interactive Canvas charts and controls
  scripts/dev.py                 cross-platform install/build/run
  scripts/generate_demo.py       reproducible synthetic dataset
  docs/METHODOLOGY.md
  docs/API.md
  docs/VALIDATION.md
  tests/test_risklab.py
  tests/browser_smoke.py
  tests/frontend_smoke.js
```

### Testing

After compiling, from the project root:
```sh
python3 -m unittest discover -s tests -v
node --check web/frontend/app.js
node tests/frontend_smoke.js
```
Windows: use `py -3` in place of `python3`. Node is only needed for optional JS checks, not normal app usage. With Playwright installed, `python3 tests/browser_smoke.py` performs an actual browser smoke test (after `python3 -m playwright install chromium`). See validation report for which checks were actually run.

## Troubleshooting

| Issue | Fix |
|---|---|
| CMake not found | Install CMake or GCC/Clang; on Windows install MSVC C++ Build Tools, use Developer PowerShell. |
| Compilation fails | Confirm C++17 or newer; remove only the generated `build/` directory if a stale generator conflicts; rerun the commands. |
| Python or pip missing | Install supported Python, ensure `py -3 --version`/ `python3 --version` works. Use the runner-created virtual environment. |
| NSE request fails | Verify internet, DNS, corporate firewall or proxy; check NSE's official MCP status. The tool does not bypass access controls. Rerun once or use an explicitly selected CSV. |
| Kotak fails | Install official `kotakneoapi` in the same project venv, set the correct consumer key, check entitlement and broker service. No MPIN/TOTP needed for the documented quotes/history methods. |
| No fresh quotes | Inspect exchange time; NSE is delayed, weekends/holidays may show last session. Do not assume fresh prices. |
| CORS / blocked local origin | Open the exact printed localhost URL, not the HTML file directly. UI and API use the same origin. Do not expose the server publicly or disable browser security. |
| No walk-forward windows | Increase history (e.g. 24 months), or reduce train/test windows. |
| Large loss gaps | Inspect flagged dates and corporate actions. Import verified adjusted daily series if necessary. |
| UI slow | Switch from all paths to sample/fan; reduce simulation count or horizon. |

This app is a personal research tool; no profitability claims, investment advice, account access or trade execution.
