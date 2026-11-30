"""Unit tests for the proof-of-work blockchain layer.

Run from the repository root:  pytest -q
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from blockchain.block import Block  # noqa: E402
from blockchain.chain import Blockchain  # noqa: E402

DIFFICULTY = 2  # low difficulty keeps the tests fast


@pytest.fixture
def chain():
    bc = Blockchain(difficulty=DIFFICULTY)
    bc.add_fingerprint("user-a", [10, 5, 1, 0.1, 0.2, 0.3, 0.4, 16])
    bc.add_fingerprint("user-b", [8, 7, 2, 0.5, 0.6, 0.7, 0.8, 17])
    return bc


def test_genesis_block_is_created_and_mined():
    bc = Blockchain(difficulty=DIFFICULTY)
    assert len(bc.chain) == 1
    genesis = bc.chain[0]
    assert genesis.previous_hash == "0"
    assert genesis.hash.startswith("0" * DIFFICULTY)


def test_new_blocks_link_to_previous(chain):
    for i in range(1, len(chain.chain)):
        assert chain.chain[i].previous_hash == chain.chain[i - 1].hash
    assert chain.verify_chain()


def test_tampering_with_transaction_is_detected(chain):
    chain.chain[1].transactions[0]["fingerprint_id"] = "attacker"
    assert not chain.verify_chain()
    assert chain.find_invalid_block()[0] == 1


def test_recomputing_hash_without_mining_is_detected(chain):
    # An attacker edits data and recomputes the hash but skips proof-of-work
    block = chain.chain[1]
    block.transactions[0]["fingerprint_id"] = "attacker"
    block.hash = block.calculate_hash()
    # Either PoW fails, or (if lucky) the link from block 2 is broken
    assert not chain.verify_chain()


def test_broken_link_is_detected(chain):
    chain.chain[2].previous_hash = "f" * 64
    assert not chain.verify_chain()


def test_save_and_load_round_trip(chain, tmp_path):
    path = tmp_path / "chain.json"
    chain.save_chain(str(path))
    loaded = Blockchain.load_chain(str(path))
    assert loaded.verify_chain()
    assert [b.hash for b in loaded.chain] == [b.hash for b in chain.chain]


def test_load_missing_file_creates_fresh_chain(tmp_path):
    bc = Blockchain.load_chain(str(tmp_path / "missing.json"))
    assert len(bc.chain) == 1


def test_fingerprint_verification(chain):
    ok, _ = chain.verify_fingerprint("user-a", [10, 5, 1, 0.1, 0.2, 0.3, 0.4, 16])
    assert ok
    ok, _ = chain.verify_fingerprint("user-a", [100, 1, 50, 9, 9, 9, 9, 151])
    assert not ok


def test_block_dict_round_trip():
    block = Block(1, "abc")
    block.add_transaction("id", [1, 2, 3])
    block.mine_block(DIFFICULTY)
    clone = Block.from_dict(block.to_dict())
    assert clone.hash == block.hash
    assert clone.verify_block()
