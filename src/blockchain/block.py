import hashlib
import json
from time import time

class Block:
    def __init__(self, index, previous_hash, timestamp=None):
        """Initialize a block in the blockchain"""
        self.index = index
        self.timestamp = timestamp or time()
        self.previous_hash = previous_hash
        self.transactions = []
        self.nonce = 0
        self.hash = self.calculate_hash()

    def add_transaction(self, fingerprint_id, feature_vector, encrypted_data=None):
        """Add a transaction to the block"""
        transaction = {
            'fingerprint_id': fingerprint_id,
            'feature_vector': feature_vector.tolist() if hasattr(feature_vector, 'tolist') else feature_vector,
            'timestamp': time(),
            'encrypted_data': encrypted_data
        }
        self.transactions.append(transaction)
        self.hash = self.calculate_hash()
        return True

    def calculate_hash(self):
        """Calculate block hash using SHA-256"""
        block_string = json.dumps({
            'index': self.index,
            'timestamp': self.timestamp,
            'transactions': self.transactions,
            'previous_hash': self.previous_hash,
            'nonce': self.nonce
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

    def mine_block(self, difficulty):
        """Mine the block with proof of work"""
        target = '0' * difficulty
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
        print(f"Block mined! Hash: {self.hash} (nonce={self.nonce})")
        return self.hash

    def verify_block(self):
        """Verify block integrity"""
        return self.hash == self.calculate_hash()

    def to_dict(self):
        """Convert block to dictionary format"""
        return {
            'index': self.index,
            'timestamp': self.timestamp,
            'transactions': self.transactions,
            'previous_hash': self.previous_hash,
            'nonce': self.nonce,
            'hash': self.hash
        }

    @staticmethod
    def from_dict(block_dict):
        """Create a block from dictionary format"""
        block = Block(
            block_dict['index'],
            block_dict['previous_hash'],
            block_dict['timestamp']
        )
        block.transactions = block_dict['transactions']
        block.nonce = block_dict['nonce']
        block.hash = block_dict['hash']
        return block 