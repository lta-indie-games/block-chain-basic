# Blockchain Basic (Python + Flask) — Basic (No Wallet)

A minimal blockchain to learn the core ideas: **blocks**, **transactions**, **mempool**, **mining (Proof‑of‑Work)**, and **“longest valid chain”** consensus across multiple nodes.  
This version **does not include wallets or signatures**.

> ⚠️ For learning only. **Not for production**: no signatures, no double‑spend protection, in‑memory storage, extremely simple networking.

---

## Features
- **Blocks & Transactions**: transactions go into a mempool; mining writes them into a block.
- **Proof‑of‑Work (PoW)**: adjustable `difficulty` (default 4).
- **Consensus**: pick the **longest valid chain** when resolving between nodes.
- **Simple REST API** (Flask).
- **Multi‑node demo**: nodes can register each other and resolve to the longest chain.

---

## Requirements
- Python **3.11+** or **3.12**
- `pip`
- Works on Windows/macOS/Linux

> **Windows tip**: if `python` isn’t found, use the Python Launcher:
> - Check: `py --version`
> - Disable Windows Store app aliases: Settings → Apps → Advanced app settings → **App execution aliases** → turn **OFF** `python.exe`/`python3.exe`.

---

## Setup & Run

### 1) Create a virtual env and install deps

**Windows (PowerShell):**
```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install flask requests
```

**macOS/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install flask requests
```

## Project layout

your-chain/
├─ blockchain.py   # core blockchain (block, tx, PoW, validation)
└─ node.py         # REST API (create tx, mine, view chain, register/resolve nodes)

## Run one or two nodes

**Node 1:**
```bash
python node.py --port 5000
```

**Node 2 (optional, in another terminal):**
```bash
python node.py --port 5001
```

# API & Example Calls

## Get the entire chain

```bash
GET /chain
```

```powershell
curl.exe -i http://127.0.0.1:5000/chain
```

## Create a transaction (goes to mempool; not yet in a block)

```pgsql
POST /transactions/new
Content-Type: application/json
Body: { "sender": "alice", "recipient": "bob", "amount": 12.5, "metadata": "optional" }
```

**Windows:**

```powershell
curl.exe -X POST "http://127.0.0.1:5000/transactions/new" `
  -H "Content-Type: application/json" `
  -d "{""sender"":""alice"",""recipient"":""bob"",""amount"":12.5}"

```

**macOS/Linux:**

```bash
curl -X POST http://127.0.0.1:5000/transactions/new \
  -H "Content-Type: application/json" \
  -d '{"sender":"alice","recipient":"bob","amount":12.5}'
```

## Mine a block (writes current mempool into a new block)

```bash
GET /mine?miner=YOUR_ADDRESS
```

**Example:**
```powershell
curl.exe "http://127.0.0.1:5000/mine?miner=node1"
```

## Register another node

```bash
POST /nodes/register
Body: { "nodes": ["http://127.0.0.1:5001"] }
```

**Example:**

```powershell
curl.exe -X POST "http://127.0.0.1:5000/nodes/register" `
  -H "Content-Type: application/json" `
  -d "{""nodes"": [""http://127.0.0.1:5001""]}"
```

## Resolve to the “longest valid chain”

```bash
GET /nodes/resolve
```

**Example:**

```powershell
curl.exe http://127.0.0.1:5000/nodes/resolve
```

# Standard Flow

## Create a transaction → it sits in the mempool (unconfirmed).
## Mine (/mine) → mempool is written into a new block, appended to the chain.
## Multi‑node: register peers, then call /nodes/resolve to pick the longest valid chain.

# Configuration

## PoW difficulty: set when starting the node (in node.py):

```python
blockchain = Blockchain(difficulty=4)  # lower to 2–3 to mine faster when demoing
```
