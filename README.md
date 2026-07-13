# docsismonitor

An async SNMP to Prometheus exporter for CMTS health. Polls a list of CMTS over
SNMP v2c and exposes CPU, downstream, and upstream utilization as Prometheus
gauges, ready for Grafana.

## How it works

- `asyncio` polls every target concurrently on a 15-second loop.
- Each metric becomes a labeled Prometheus gauge (`cmts_cpu_percent{host=...}` and so on).
- Metrics are served on `:9100` for Prometheus to scrape.
- Targets and the SNMP community come from environment variables, so no device
  addresses or credentials live in the code.

## Setup

    pip install -r requirements.txt

## Run

    export SNMP_COMMUNITY=your_read_only_community
    export CMTS_HOSTS=10.0.0.11,10.0.0.12
    python main.py

Then point Prometheus at `http://<this-host>:9100`.

## Before it works against real gear

The MIB OIDs in `main.py` are placeholders (`1.3.6.1.4.1.x.y.z`). Swap them for your
platform's real DOCSIS/CMTS OIDs (cBR-8, Casa, and so on). Pull them from the vendor
MIBs or an `snmpwalk`.

## Notes

- SNMP v2c is used for simplicity. Move to v3 (auth + priv) for anything real.
- Read-only community strings are still credentials. Keep them in the environment or a
  secrets manager, never in the repo.
