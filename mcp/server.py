#!/usr/bin/env python3
"""
UPS-BMP MCP server — serve the UPS Best-Management-Practices ontology
(doi:10.5281/zenodo.25333960, CC BY 4.0) to any MCP-speaking agent.

Tools:
  list_practices   -> the six practices with parameters and groundings
  get_ontology     -> raw Turtle text of ups_bmp.ttl
  audit_hourly_csv -> run the BMP rule engine over an hourly CSV, return findings

Run:  python server.py            (stdio transport)
Client config (Claude Desktop / Cursor / pi):
  {"mcpServers":{"ups-bmp":{"command":"python","args":["/abs/path/mcp/server.py"]}}}
"""
import csv, io, json, os, re
from datetime import datetime, timedelta
from mcp.server.mcpserver import MCPServer

HERE = os.path.dirname(os.path.abspath(__file__))
TTL = open(os.path.join(HERE, "..", "ontology", "ups_bmp.ttl")).read()

mcp = MCPServer("ups-bmp")

PRACTICES = [
 {"id":"BMP01","name":"Excessive transfer frequency","param":"max_transfers_per_day","default":4,
  "grounding":"cycle-wear practice; IEEE 1188 test cadence family",
  "cost_note":"avoidable transfers shorten string life"},
 {"id":"BMP02","name":"Unattended-hour transfer","param":"unattended_window 00:00-05:59","default":None,
  "grounding":"tests belong in attended maintenance windows","cost_note":"unattended risk, overtime labour"},
 {"id":"BMP03","name":"Prolonged on-battery run","param":"max_consecutive_ob_hours","default":4,
  "grounding":"deep-discharge stress; charger-fault precursor","cost_note":"early failure precursor"},
 {"id":"BMP04","name":"Power-quality burst","param":"pq_burst_per_hour","default":5,
  "grounding":"IEEE 1159 monitoring practice","cost_note":"precursor of load loss"},
 {"id":"BMP05","name":"Alarm-severity transfer","param":"any","default":None,
  "grounding":"alarm transfer = abnormal condition","cost_note":"inspect now, not at post-mortem"},
 {"id":"BMP06","name":"Missing exercise","param":"exercise_interval_days","default":30,
  "grounding":"periodic exercise/testing cadence (IEEE 1188 family)",
  "cost_note":"unexercised strings hide failed cells until the outage needs them"},
]

@mcp.tool()
def list_practices() -> str:
    """Six machine-checkable UPS best-management practices with parameters."""
    return json.dumps(PRACTICES, indent=1)

@mcp.tool()
def get_ontology() -> str:
    """Return the UPS-BMP ontology (Turtle/OWL 2, CC BY 4.0)."""
    return TTL

@mcp.tool()
def audit_hourly_csv(csv_text: str) -> str:
    """Audit hourly event-count CSV.
    Columns: timestamp, on_battery_alarm_rows, on_battery_normal_rows, non_ob_event_rows.
    Returns JSON findings per practice (days fired)."""
    P = dict(max_t=4, lo=0, hi=5, max_ob=4, burst=5, exercise=30)
    rows = []
    rdr = csv.DictReader(io.StringIO(csv_text))
    cols = {c.lower().strip(): c for c in (rdr.fieldnames or [])}
    def pick(*names):
        for n in names:
            for lc, orig in cols.items():
                if n in lc: return orig
        return None
    ct = pick("timestamp", "time", "date")
    ca = pick("on_battery_alarm_rows", "alarm")
    cn = pick("on_battery_normal_rows", "normal")
    cx = pick("non_ob_event_rows", "non_ob")
    if not ct: return json.dumps({"error": "no timestamp column"})
    for r in rdr:
        try: t = datetime.fromisoformat(r[ct].replace("Z", "+00:00")).replace(tzinfo=None)
        except Exception: continue
        rows.append((t, int(r.get(ca) or 0) if ca else 0,
                     int(r.get(cn) or 0) if cn else 0, int(r.get(cx) or 0) if cx else 0))
    if not rows: return json.dumps({"error": "no valid rows"})
    rows.sort(key=lambda x: x[0])
    hits = {b: set() for b in ("BMP01","BMP02","BMP03","BMP04","BMP05","BMP06")}
    per_day, ob_day, run = {}, {}, 0
    prev_ob_day = None
    for t, oba, obn, non in rows:
        d = t.date(); ob = oba + obn
        per_day[d] = per_day.get(d, 0) + ob
        if ob:
            ob_day[d] = True
            run = run + 1 if prev_ob_day == d - timedelta(days=0) and prev_ob_day == t.date() else run
            run = run + 1
            prev_ob_day = d
            if run >= P["max_ob"]: hits["BMP03"].add(str(d))
            if P["lo"] <= t.hour <= P["hi"]: hits["BMP02"].add(str(d))
        else:
            if prev_ob_day != d: run = 0
        if non >= P["burst"]: hits["BMP04"].add(str(d))
        if oba >= 1: hits["BMP05"].add(str(d))
    for d, n in per_day.items():
        if n > P["max_t"]: hits["BMP01"].add(str(d))
    if ob_day:
        since, d = 0, min(ob_day)
        end = max(ob_day)
        while d <= end:
            since = 0 if d in ob_day else since + 1
            if since >= P["exercise"]: hits["BMP06"].add(str(d))
            d += timedelta(days=1)
    out = {b: {"days_fired": len(v), "days": sorted(v)[:40]} for b, v in hits.items() if v}
    out["_meta"] = {"rows": len(rows), "window_days": len(per_day),
                    "method": "doi:10.5281/zenodo.25333960"}
    return json.dumps(out, indent=1)

if __name__ == "__main__":
    mcp.run()
