# tx-receipt-parser

Reads a JSON file of transaction receipts and prints gas used and log counts per
transaction, plus a one-line aggregate. Handy when you want a pass/fail and
cost breakdown without booting a node client.

## Quick start

```
python cli.py receipts.json --failed-only
```

The file may be a plain JSON array or an object with a `receipts` key. Numeric
fields accept hex strings (`"0x5208"`) or plain integers.

## Options

| Flag | Default | Meaning |
| --- | --- | --- |
| `path` | required | JSON file holding one or more receipts |
| `--failed-only` | off | keep only receipts with status `0x0` |
| `--json` | off | print the aggregate as a single JSON object |
| `--quiet` | off | skip per-receipt rows, print the total line only |

## Input

```json
[
  {"transactionHash": "0xaaa111", "status": "0x1", "gasUsed": "0x5208", "blockNumber": "0x10", "logs": [{}, {}]},
  {"transactionHash": "0xbbb222", "status": "0x0", "gasUsed": "0x7d0", "blockNumber": "0x11", "logs": []}
]
```

## Output

```
0xaaa111     OK    gas=21000     logs=2   block=16
0xbbb222     FAIL  gas=2000      logs=0   block=17
receipts=2 failed=1 gas=23000 logs=2
```

`status` accepts `0x0`/`0x1`, `0`/`1`, or a boolean. Anything outside that range
stops the run with an error instead of being silently coerced.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | file parsed, output written |
| 1 | malformed receipt or invalid JSON |
| 2 | input file missing |

## Tests

```
python -m unittest discover -s tests
```
