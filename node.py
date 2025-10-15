# node.py
import argparse
from flask import Flask, request, jsonify
import requests
from blockchain import Blockchain, chain_from_dicts, block_from_dict

app = Flask(__name__)
blockchain = Blockchain(difficulty=4)  # có thể giảm về 3 nếu máy yếu

@app.get("/chain")
def get_chain():
    return jsonify({
        "length": len(blockchain.chain),
        "difficulty": blockchain.difficulty,
        "chain": blockchain.to_dict(),
    })

@app.post("/transactions/new")
def new_transaction():
    data = request.get_json(force=True)
    required = {"sender", "recipient", "amount"}
    if not data or not required.issubset(data):
        return jsonify({"error": "sender, recipient, amount are required"}), 400
    index = blockchain.new_transaction(
        data["sender"], data["recipient"], float(data["amount"]), data.get("metadata")
    )
    return jsonify({"message": f"Transaction will be included in block {index}"}), 201

@app.get("/mine")
def mine():
    miner = request.args.get("miner")
    if not miner:
        return jsonify({"error": "Provide ?miner=YOUR_ADDRESS"}), 400
    block = blockchain.mine(miner)
    return jsonify({"message": "Block mined", "block": vars(block)})

@app.post("/nodes/register")
def register_nodes():
    data = request.get_json(force=True)
    nodes = data.get("nodes")
    if not nodes or not isinstance(nodes, list):
        return jsonify({"error": "Provide JSON: {\"nodes\": [\"http://host:port\", ...]}"}), 400
    for n in nodes:
        blockchain.register_node(n)
    return jsonify({"message": "Nodes registered", "total_nodes": list(blockchain.nodes)}), 201

@app.get("/nodes/resolve")
def consensus():
    """
    Cơ chế 'chuỗi dài nhất': nếu phát hiện node khác có chain dài & hợp lệ hơn → thay thế.
    """
    replaced = False
    current_len = len(blockchain.chain)

    for node in blockchain.nodes:
        try:
            r = requests.get(f"{node}/chain", timeout=5)
            if r.status_code != 200:
                continue
            data = r.json()
            length = data["length"]
            foreign_chain = chain_from_dicts(data["chain"])

            if length > current_len and blockchain.valid_chain(foreign_chain):
                blockchain.chain = foreign_chain
                replaced = True
                current_len = length
        except Exception:
            continue

    return jsonify({
        "replaced": replaced,
        "length": len(blockchain.chain),
        "chain": blockchain.to_dict(),
        "nodes": list(blockchain.nodes),
    })

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()
    app.run(host="0.0.0.0", port=args.port, debug=False)
