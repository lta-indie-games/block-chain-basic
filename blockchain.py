# blockchain.py
import time
import json
import hashlib
from dataclasses import dataclass, asdict
from typing import List, Dict

@dataclass
class Block:
    index: int
    timestamp: float
    transactions: List[Dict]
    previous_hash: str
    nonce: int = 0
    hash: str = ""

class Blockchain:
    def __init__(self, difficulty: int = 4):
        self.chain: List[Block] = []
        self.mempool: List[Dict] = []
        self.nodes = set()
        self.difficulty = difficulty
        self._create_genesis_block()

    # ====== Khối khởi thủy (genesis) ======
    def _create_genesis_block(self):
        genesis = Block(
            index=0,
            timestamp=time.time(),
            transactions=[],
            previous_hash="0" * 64,
            nonce=0,
        )
        genesis.hash = self._proof_of_work(genesis)
        self.chain.append(genesis)

    # ====== Giao dịch ======
    def new_transaction(self, sender: str, recipient: str, amount: float, metadata=None) -> int:
        tx = {
            "sender": sender,
            "recipient": recipient,
            "amount": amount,
            "metadata": metadata,
            "ts": time.time(),
        }
        self.mempool.append(tx)
        return self.last_block.index + 1

    @property
    def last_block(self) -> Block:
        return self.chain[-1]

    # ====== Băm & Đào ======
    def _compute_hash(self, block: Block) -> str:
        # Không đưa field 'hash' vào dữ liệu băm
        block_dict = asdict(block).copy()
        block_dict.pop("hash", None)
        block_string = json.dumps(block_dict, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(block_string.encode()).hexdigest()

    def _proof_of_work(self, block: Block) -> str:
        prefix = "0" * self.difficulty
        while True:
            h = self._compute_hash(block)
            if h.startswith(prefix):
                return h
            block.nonce += 1

    def mine(self, miner_address: str) -> Block:
        if not miner_address:
            raise ValueError("miner_address is required")

        # Phần thưởng khối (coinbase) rất nhỏ cho ví dụ
        self.new_transaction("NETWORK", miner_address, 1.0)

        new_block = Block(
            index=self.last_block.index + 1,
            timestamp=time.time(),
            transactions=self.mempool.copy(),
            previous_hash=self.last_block.hash,
            nonce=0,
        )
        new_block.hash = self._proof_of_work(new_block)
        self.chain.append(new_block)
        self.mempool.clear()
        return new_block

    # ====== Hợp lệ chuỗi ======
    def valid_block(self, block: Block, previous: Block) -> bool:
        if previous.index + 1 != block.index:
            return False
        if previous.hash != block.previous_hash:
            return False
        if not block.hash or not block.hash.startswith("0" * self.difficulty):
            return False
        # Hash phải đúng với nội dung block
        if self._compute_hash(block) != block.hash:
            return False
        return True

    def valid_chain(self, chain: List[Block]) -> bool:
        if not chain:
            return False
        for i in range(1, len(chain)):
            if not self.valid_block(chain[i], chain[i - 1]):
                return False
        return True

    # ====== Tiện ích ======
    def to_dict(self) -> List[Dict]:
        return [asdict(b) for b in self.chain]

    def register_node(self, address: str):
        # address dạng "http://127.0.0.1:5001"
        self.nodes.add(address)


# Helpers để chuyển đổi JSON <-> Block khi đồng bộ giữa các node
def block_from_dict(d: Dict) -> Block:
    return Block(
        index=d["index"],
        timestamp=d["timestamp"],
        transactions=d["transactions"],
        previous_hash=d["previous_hash"],
        nonce=d.get("nonce", 0),
        hash=d.get("hash", ""),
    )

def chain_from_dicts(chain_dicts: List[Dict]) -> List[Block]:
    return [block_from_dict(b) for b in chain_dicts]
