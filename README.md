# Lightweight Authentication for LIN/CAN Probes

[![Dashboard packaging](https://github.com/SyedTashfin/Lightweight-Authentication-for-LIN-CAN-Probes/actions/workflows/dashboard-packaging.yml/badge.svg)](https://github.com/SyedTashfin/Lightweight-Authentication-for-LIN-CAN-Probes/actions/workflows/dashboard-packaging.yml)

Classic automotive buses (LIN/CAN) lack built-in message authentication, so any ECU on the bus can inject or replay frames. This research prototype implements and evaluates a lightweight message-authentication scheme for resource-constrained probes.

## What it does

- **15-bit truncated MAC** (`mac_implementation.py`): SHA-256 truncation with HOTP-style offset selection, binding the probe identity, a nonce, and a sequence number into the tag — small enough to fit within LIN/CAN frame payload constraints.
- **Attack simulator** (`attack_simulator.py`): demonstrates replay (and injection) attacks against an unauthenticated bus.
- **Virtual CAN network** (`virtual_can.py`): a software CAN with ECUs and probes for reproducible experiments.
- **Performance analysis** (`performance_analyzer.py`, `performance_charts.py`): measures latency, throughput, and per-frame security cost; charts are generated under `public/images/`.
- **Web dashboard** (`public/index.html` + FastAPI `api/index.py`): renders the architecture, protocol flow, attack-prevention, and performance results.

## Run the dashboard locally

Use Python 3.11 in an isolated environment. The requirements file pins
all resolved dependencies and their distribution hashes.

```bash
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
python -m pip check
python -m unittest discover -s tests -v
uvicorn server:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. The packaging tests check only the local and
serverless ASGI dashboard roots, the local health endpoint and one bundled
image. They invoke no simulated bus operations, run endpoints or external
services, and are not a security or simulation benchmark.

`requirements.in` lists the reviewed direct versions. Regenerate the Python 3.11
lock using `uv pip compile --python-version 3.11 --universal --generate-hashes
--output-file requirements.txt requirements.in`; review dependency advisories
and re-run the packaging tests before merging.

## Structure

| File | Purpose |
| --- | --- |
| `mac_implementation.py` | Truncated-SHA-256 MAC (compute + verify) |
| `virtual_can.py` | Virtual CAN network, ECUs, probes |
| `attack_simulator.py` | Replay/injection attack simulation |
| `performance_analyzer.py` | Latency/throughput/security-cost measurement |
| `server.py`, `api/index.py` | FastAPI backend for the dashboard |
| `public/` | Static dashboard + generated charts |

## Scope

A historical research prototype for controlled, software-only civilian automotive
simulation. It is not a production CAN security product. A 15-bit truncated
tag has substantially limited authentication strength and does not establish
safety, suitability for real vehicles, or resistance to an active adversary.
Never deploy this experiment on an actual ECU or vehicle. The packaging checks
verify only that the supplied static dashboard can be served locally; they do
not validate the cryptographic scheme. Use the existing synthetic data only.
The optional hosted demo is separate; its deployed runtime is not established
by the local packaging checks.
