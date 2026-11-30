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
    
    def verify_fingerprint(self, fingerprint_id, feature_vector, similarity_threshold=0.7):
        """Verify a fingerprint against stored templates"""
        # First try exact ID match
        for block in reversed(self.chain):  # Start from most recent
            for transaction in block.transactions:
                if transaction['fingerprint_id'] == fingerprint_id:
                    stored_vector = transaction['feature_vector']
                    similarity = self.calculate_similarity(feature_vector, stored_vector)
                    if similarity >= similarity_threshold:
                        return True, transaction.get('encrypted_data')
        
        # If no exact match, try similarity-based matching
        best_match = None
        best_similarity = 0.0
        
        for block in reversed(self.chain):
            for transaction in block.transactions:
                stored_vector = transaction['feature_vector']
                similarity = self.calculate_similarity(feature_vector, stored_vector)
                if similarity > best_similarity and similarity >= similarity_threshold:
                    best_similarity = similarity
                    best_match = transaction
        
        if best_match:
            return True, best_match.get('encrypted_data')
        
        return False, None
    
    def calculate_similarity(self, vector1, vector2):
        """Calculate similarity between two feature vectors using advanced minutiae matching"""
        if not vector1 or not vector2:
            return 0.0
        
        # Convert to numpy arrays if they aren't already
        import numpy as np
        if isinstance(vector1, list):
            vector1 = np.array(vector1)
        if isinstance(vector2, list):
            vector2 = np.array(vector2)
        
        # Handle different vector structures
        if len(vector1) < 3 or len(vector2) < 3:
            return 0.0
        
        # Extract minutiae counts (first 3 elements)
        counts1 = np.array(vector1[:3])
        counts2 = np.array(vector2[:3])
        
        # Handle different vector structures - some might be 2D arrays
        if counts1.ndim > 1:
            counts1 = counts1.flatten()
        if counts2.ndim > 1:
            counts2 = counts2.flatten()
        
        # Ensure both are 1D arrays of the same length
        min_len = min(len(counts1), len(counts2))
        counts1 = counts1[:min_len]
        counts2 = counts2[:min_len]
        
        # Calculate count similarity (weighted)
        count_similarity = 1.0 - np.linalg.norm(counts1 - counts2) / (np.sum(counts1) + np.sum(counts2) + 1e-6)
        count_similarity = max(0.0, count_similarity)
        
        # If we have position data (more than 3 elements)
        if len(vector1) > 3 and len(vector2) > 3:
            # Extract position data (skip the first 3 count elements)
            pos1 = np.array(vector1[3:])
            pos2 = np.array(vector2[3:])
            
            # Handle different vector structures - flatten if needed
            if pos1.ndim > 1:
                pos1 = pos1.flatten()
            if pos2.ndim > 1:
                pos2 = pos2.flatten()
            
            # Ensure both vectors have the same length for position comparison
            min_len = min(len(pos1), len(pos2))
            if min_len > 0:
                pos1 = pos1[:min_len]
                pos2 = pos2[:min_len]
                
                # Calculate position similarity using normalized coordinates
                pos_distance = np.linalg.norm(pos1 - pos2)
                max_pos_distance = np.sqrt(len(pos1)) * 2.0  # Maximum possible distance for normalized coords
                pos_similarity = max(0.0, 1.0 - (pos_distance / max_pos_distance))
            else:
                pos_similarity = 0.0
        else:
            pos_similarity = 0.0
        
        # Weighted combination: 60% count similarity, 40% position similarity
        final_similarity = 0.6 * count_similarity + 0.4 * pos_similarity
        
        return final_similarity
    
    def find_fingerprint_by_similarity(self, feature_vector, similarity_threshold=0.7):
        """Find a fingerprint by similarity matching (for real-time sensor use)"""
        best_match = None
        best_similarity = 0.0
        
        for block in reversed(self.chain):
            for transaction in block.transactions:
                stored_vector = transaction['feature_vector']
                similarity = self.calculate_similarity(feature_vector, stored_vector)
                if similarity > best_similarity and similarity >= similarity_threshold:
                    best_similarity = similarity
                    best_match = transaction
        
        return best_match, best_similarity
    
    def verify_chain(self):
        """Verify the integrity of the entire blockchain.

        Checks, for every block (genesis included):
        - the stored hash matches a fresh recomputation (no tampered data),
        - the hash satisfies the proof-of-work difficulty target,
        - the index is sequential and previous_hash links to the prior block.
        """
        return self.find_invalid_block() is None

    def find_invalid_block(self):
        """Return (index, reason) for the first invalid block, or None if the chain is valid."""
        if not self.chain:
            return (0, "chain is empty")

        target = '0' * self.difficulty
        for i, block in enumerate(self.chain):
            if block.index != i:
                return (i, "index out of sequence")
            if block.hash != block.calculate_hash():
                return (i, "hash mismatch (block data was modified)")
            if not block.hash.startswith(target):
                return (i, "proof-of-work target not met")
            if i == 0:
                if block.previous_hash != "0":
                    return (i, "invalid genesis block")
            elif block.previous_hash != self.chain[i - 1].hash:
                return (i, "broken link to previous block")

        return None
    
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
        
        # Bypass __init__ so we don't mine a throwaway genesis block on every load
        blockchain = cls.__new__(cls)
        blockchain.difficulty = chain_data['difficulty']
        blockchain.pending_transactions = []
        blockchain.chain = [Block.from_dict(block_dict) for block_dict in chain_data['blocks']]

        invalid = blockchain.find_invalid_block()
        if invalid:
            print(f"WARNING: blockchain file '{filename}' failed integrity check "
                  f"at block {invalid[0]}: {invalid[1]}")

        return blockchain 