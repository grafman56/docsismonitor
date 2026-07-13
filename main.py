#!/usr/bin/env python3
import os, asyncio
from prometheus_client import start_http_server, Gauge
from pysnmp.hlapi.asyncio import *
from ipaddress import ip_address

# Targets and community come from the environment so nothing sensitive is in the repo:
#   export CMTS_HOSTS=10.0.0.11,10.0.0.12
#   export SNMP_COMMUNITY=your_ro_community
CMTS_HOSTS = [h.strip() for h in os.environ.get("CMTS_HOSTS", "10.0.0.11,10.0.0.12").split(",") if h.strip()]
COMMUNITY = os.environ.get("SNMP_COMMUNITY", "public")

# Replace with your DOCSIS/CMTS MIB OIDs
OIDS = {
    "cmts_cpu": ObjectType(ObjectIdentity("1.3.6.1.4.1.x.y.z")),      # example placeholder
    "ds_util":  ObjectType(ObjectIdentity("1.3.6.1.4.1.x.y.z2")),     # %
    "us_util":  ObjectType(ObjectIdentity("1.3.6.1.4.1.x.y.z3")),     # %
}

# Prometheus metrics
g_cpu = Gauge("cmts_cpu_percent", "CMTS CPU percent", ["host"])
g_ds  = Gauge("cmts_downstream_util_percent", "Downstream utilization %", ["host"])
g_us  = Gauge("cmts_upstream_util_percent", "Upstream utilization %", ["host"])

async def snmp_get(host, obj):
    iterator = getCmd(
        SnmpEngine(),
        CommunityData(COMMUNITY, mpModel=1),  # v2c
        UdpTransportTarget((host, 161), timeout=1, retries=1),
        ContextData(),
        obj
    )
    error_indication, error_status, error_index, var_binds = await iterator
    if error_indication or error_status:
        raise RuntimeError(f"SNMP error on {host}: {error_indication or error_status.prettyPrint()}")
    return float(var_binds[0][1])

async def poll_host(host):
    while True:
        try:
            cpu = await snmp_get(host, OIDS["cmts_cpu"])
            ds  = await snmp_get(host, OIDS["ds_util"])
            us  = await snmp_get(host, OIDS["us_util"])
            g_cpu.labels(host).set(cpu)
            g_ds.labels(host).set(ds)
            g_us.labels(host).set(us)
        except Exception as e:
            # Optionally add a Prometheus "up" gauge
            print(f"[WARN] {host}: {e}")
        await asyncio.sleep(15)

async def main():
    # Basic sanity check on IPs
    for h in CMTS_HOSTS: ip_address(h)
    tasks = [asyncio.create_task(poll_host(h)) for h in CMTS_HOSTS]
    await asyncio.gather(*tasks)

if __name__ == "__main__":
    start_http_server(9100)
    asyncio.run(main())
