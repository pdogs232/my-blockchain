import hashlib
import json 
from textwrap import dedent
from time import time
from uuid import uuid4
from flask import Flask

class Blockchain(object): 
    def __init__(self):
        self.chain = [] # to store the chain
        self.current_transactions = [] #to store transactions

        self.new_block(previous_hash = 1, proof = 100) #creates genesis block


    def new_block(self, proof, previous_hash=None): #creates a new block and adds it to the chain

        block = {
                'index': len(self.chain) + 1,
                'timestamp': time(),
                'transactions': self.transactions,
                'proof': proof,
                'previous_hash': previous_hash or self.hash(self.chain[-1]) #either links it to previous hash, or most recent block's hash
                }

        self.current_transactions = [] #resets the transaction list
        
        self.chain.append(block)
        return block



    def new_transaction(self, sender, recipient, amount): #Adds a new transaction to the list of transactions
        self.current_transactions.append({
            'sender': sender,
            'recipient': recipient,
            'amount': amount
            })

        return self.last_block['index'] + 1 #returns the index of this new block



    def proof_of_work(self, last_proof):
        proof = 0

        while self.valid_proof(last_proof, proof) is False:
            proof += 1

        return proof


    
    @staticmethod
    def valid_proof(last_proof, proof): #verifies the proof by checking the hash of prev proof and current proof together yields digest with 4 leading 0s
        guess = f'{last_proof}{proof}'.encode()
        guess_hash = hashlib.sha256(guess).hexdigest
        
        return guess_hash[:4] == "0000" 



    @staticmethod
    def hash(block): #hashes a block
        block_string = json.dumps(block, sort_keys = True).encode # serialises block contents
        return hashlib.sha256(block_string).hexdigest() #hashes block serialisation, gets digest in hex.
    

        
    @property
    def last_block(self): #returns last block in chain
        return self.chain[-1] 
    



app = Flask(__name__) #init node

node_identifier = str(uuid4()).replace('-','') #generates globally unique id for our node

blockchain = Blockchain()

@app.route('/mine', methods=['GET'])
def mine():
    return "Mining a new block"


@app.route('/transactions/new/', methods = ['POST'])
def new_transaction:
    return "Adding a new transaction"


@app.route('/chain', methods=['GET'])
def full_chain():
    response = {
            'chain': blockchain.chain,
            'length': len(blockchain.chain)
            }
    return jsonify(response), 200

@app.route('/transactions/new', methods=['POST'])
def new_transaction():
    valuies


if __name__ == '__main__':
    app.run(host='0.0.0.0', port = 5000)




""" The structure of a block:
block = {
    'index': 1,
    'timestamp': 1506057125.900785,
    'transactions': [
        {
            'sender': "8527147fe1f5426f9dd545de4b27ee00",
            'recipient': "a77f5cdfa2934df3954a5c7c7da5df1f",
            'amount': 5,
        }
    ],
    'proof': 324984774000,
    'previous_hash': "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
}
"""


