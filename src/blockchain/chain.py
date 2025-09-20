import json
import os
from time import time
from .block import Block

class Blockchain:
    def __init__(self, difficulty=4):
        """Initialize the blockchain"""
        self.chain = []
        self.difficulty = difficulty
        self.pending_transactions = []
        
        # Create genesis block if chain is empty
        if not self.chain:
            self.create_genesis_block()
    
    def create_genesis_block(self):
        """Create the first block in the chain"""
        genesis_block = Block(0, "0")
        genesis_block.mine_block(self.difficulty)
        self.chain.append(genesis_block)
    
    def get_latest_block(self):
        """Get the most recent block in the chain"""
        return self.chain[-1]
    
    def add_fingerprint(self, fingerprint_id, feature_vector, encrypted_data=None):
        """Add a new fingerprint transaction"""
        # Create new block
        new_block = Block(len(self.chain), self.get_latest_block().hash)
        
        # Add fingerprint transaction
        new_block.add_transaction(fingerprint_id, feature_vector, encrypted_data)
        
        # Mine the block and add to chain
        new_block.mine_block(self.difficulty)
        self.chain.append(new_block)
        return new_block
    
    def verify_fingerprint(self, fingerprint_id, feature_vector, similarity_threshold=0.8):
        """Verify a fingerprint against stored templates"""
        for block in reversed(self.chain):  # Start from most recent
            for transaction in block.transactions:
                if transaction['fingerprint_id'] == fingerprint_id:
                    stored_vector = transaction['feature_vector']
                    similarity = self.calculate_similarity(feature_vector, stored_vector)
                    if similarity >= similarity_threshold:
                        return True, transaction.get('encrypted_data')
        return False, None
    
    def calculate_similarity(self, vector1, vector2):
        """Calculate similarity between two feature vectors"""
        # Implement your similarity metric here
        # This is a placeholder - you should implement proper biometric matching
        return 0.9  # Placeholder return
    
    def verify_chain(self):
        """Verify the integrity of the entire blockchain"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]
            
            # Verify block hash
            if current_block.hash != current_block.calculate_hash():
                return False
            
            # Verify chain linkage
            if current_block.previous_hash != previous_block.hash:
                return False
        
        return True
    
    def save_chain(self, filename='blockchain.json'):
        """Save the blockchain to a file"""
        chain_data = {
            'difficulty': self.difficulty,
            'blocks': [block.to_dict() for block in self.chain]
        }
        
        with open(filename, 'w') as f:
            json.dump(chain_data, f, indent=4)
    
    @classmethod
    def load_chain(cls, filename='blockchain.json'):
        """Load the blockchain from a file"""
        if not os.path.exists(filename):
            return cls()
        
        with open(filename, 'r') as f:
            chain_data = json.load(f)
        
        blockchain = cls(difficulty=chain_data['difficulty'])
        blockchain.chain = [Block.from_dict(block_dict) for block_dict in chain_data['blocks']]
        
        return blockchain 