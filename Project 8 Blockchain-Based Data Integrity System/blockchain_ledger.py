import hashlib
import json
import time

class Block:
    def __init__(self, index, data, previous_hash):
        """
        Initialize a new Block.
        
        :param index: Position of the block in the chain.
        :param data: The actual data to be stored (e.g., log message).
        :param previous_hash: Hash of the previous block in the chain (The Link).
        """
        self.index = index
        self.timestamp = time.time()
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = 0
        self.hash = self.compute_hash()

    def compute_hash(self):
        """
        Computes the SHA-256 hash of the block content.
        """
        # Dictionary ensuring consistent ordering for hashing
        block_content = {
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }
        # Dump to JSON string, sorted keys to ensure same hash for same content
        block_string = json.dumps(block_content, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

class Blockchain:
    def __init__(self):
        """
        Initialize the Blockchain with a Genesis Block.
        """
        self.chain = []
        self.create_genesis_block()

    def create_genesis_block(self):
        """
        Creates the first block in the blockchain.
        """
        genesis_block = Block(0, "Genesis Block", "0")
        # For the genesis block, we can simulate mining or just append it
        self.chain.append(genesis_block)

    def get_latest_block(self):
        """
        Returns the most recent block in the chain.
        """
        return self.chain[-1]

    def add_block(self, data):
        """
        Creates a new block, mines it, and adds it to the chain.
        
        :param data: Data to be added to the new block.
        """
        previous_block = self.get_latest_block()
        new_block = Block(
            index=previous_block.index + 1,
            data=data,
            previous_hash=previous_block.hash
        )
        
        # Proof of Work (Mining)
        print(f"Mining block {new_block.index}...")
        self.proof_of_work(new_block)
        
        self.chain.append(new_block)
        print(f"Block {new_block.index} added: {new_block.hash}")

    def proof_of_work(self, block, difficulty=3):
        """
        Simple Proof of Work algorithm. 
        Increments nonce until the hash starts with 'difficulty' number of zeros.
        
        :param block: The block to be mined.
        :param difficulty: The number of leading zeros required.
        """
        target = '0' * difficulty
        while not block.hash.startswith(target):
            block.nonce += 1
            block.hash = block.compute_hash()

    def is_chain_valid(self):
        """
        Validates the integrity of the blockchain.
        Checks:
        1. Recalculated hash matches stored hash (Integrity Check).
        2. previous_hash matches the actual hash of the previous block (Link Check).
        """
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]

            # Check 1: Integrity Check (Has content been tampered with?)
            if current_block.hash != current_block.compute_hash():
                print(f"Integrity Error at Block {current_block.index}: Hash mismatch!")
                return False

            # Check 2: Link Check (Is the chain broken?)
            if current_block.previous_hash != previous_block.hash:
                print(f"Link Error at Block {current_block.index}: Previous hash invalid!")
                return False

        return True

    def get_chain_json(self):
        """
        Returns the chain data as a clean list of dictionaries for printing.
        """
        chain_data = []
        for block in self.chain:
            chain_data.append({
                "index": block.index,
                "timestamp": block.timestamp,
                "data": block.data,
                "previous_hash": block.previous_hash,
                "hash": block.hash,
                "nonce": block.nonce
            })
        return chain_data

# ==========================================
# Main Simulation
# ==========================================
if __name__ == "__main__":
    # 1. Create Blockchain and add blocks
    print("Initializing Data Integrity Ledger...")
    my_ledger = Blockchain()
    
    my_ledger.add_block("Log 1: User 'Alice' logged in")
    my_ledger.add_block("Log 2: File 'passwords.txt' accessed")
    my_ledger.add_block("Log 3: User 'Bob' logged out")

    # 2. Print the valid chain
    print("\n[Valid Chain State]")
    print(json.dumps(my_ledger.get_chain_json(), indent=4))
    
    print(f"\nIs chain valid? {my_ledger.is_chain_valid()}")

    # 3. Simulate an Attack
    print("\n[Simulating Tamper Attack...]")
    my_ledger.chain[1].data = "HACKED DATA: User 'Evil' granted admin"
    
    print("Block 1 data changed to 'HACKED DATA'.")

    # 4. Prove detection
    print(f"\nIs chain valid after hack? {my_ledger.is_chain_valid()}")
