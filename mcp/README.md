# UPS-BMP MCP server

Serve the [UPS Best-Management-Practices ontology](../ontology/ups_bmp.ttl)
(doi:10.5281/zenodo.25333960, CC BY 4.0) to any MCP-speaking agent
(Claude Desktop, Cursor, pi, ...).

## Tools
| tool | what an agent gets |
|---|---|
| `list_practices` | the six machine-checkable practices, parameters, groundings, cost notes |
| `get_ontology` | the raw Turtle/OWL-2 ontology text |
| `audit_hourly_csv` | run the BMP rule engine over an hourly event-count CSV → findings per practice |

## Run
```bash
pip install "mcp>=2"
python server.py            # stdio transport
```

## Client config
```json
{"mcpServers": {"ups-bmp": {
  "command": "python",
  "args": ["/absolute/path/to/mcp/server.py"]
}}}
```

## CSV shape for `audit_hourly_csv`
`timestamp,on_battery_alarm_rows,on_battery_normal_rows,non_ob_event_rows`
(hourly event counts; no identifiers required).

*The audit is a decision aid; parameters are declared practice defaults, not
standard clauses — see the paper for the full governance stance.*
