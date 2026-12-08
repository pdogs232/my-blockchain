import hashlib
import json
import requests 
from textwrap import dedent
from time import time
from uuid import uuid4
from flask import Flask, jsonify, request
from urllib.parse import urlparse

DIFFICULTY = 5 #number of leading zeros a proof's hash needs. Can be changed with --difficulty



class Blockchain(object): 
    def __init__(self):
        self.chain = [] # to store the chain
        self.current_transactions = [] #to store transactions
        self.nodes = set() #to store nodes 

        self.new_block(previous_hash = 1, proof = 100) #creates genesis block


    def new_block(self, proof, previous_hash=None): #creates a new block and adds it to the chain

        block = {
                'index': len(self.chain) + 1,
                'timestamp': time(),
                'transactions': self.current_transactions,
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



    def proof_of_work(self, last_proof): #loops the proof validation until sufficient digest is generated
        proof = 0

        while self.valid_proof(last_proof, proof) is False:
            proof += 1

        print(f'Proof: {proof}')

        return proof



    def register_node(self, address): #adds new node to list of nodes
        parsed_url = urlparse(address)
        self.nodes.add(parsed_url.netloc)



    def valid_chain(self, chain): #verifies given blockchain
        last_block = chain[0]
        current_index = 1

        while current_index < len(chain):
            block = chain[current_index]
            block = chain[current_index]
            print(f'{last_block}')
            print(f'{block}')
            print("\n-----------\n")

            if block['previous_hash'] != self.hash(last_block): #checks if the hash of the block is correct
                return False

            if not self.valid_proof(last_block['proof'], block['proof']): #verifies proof of work
                return False

            last_block = block
            current_index += 1

        return True


    
    def resolve_conflicts(self): #consensus algorithm. Resolves conflicts by replacing current chain with longest one in the network
        neighbours = self.nodes
        new_chain = None
        max_length = len(self.chain)

        for node in neighbours:
            try: #skips nodes that are offline or unreachable instead of crashing
                response = requests.get(f'http://{node}/chain', timeout=5)
            except requests.exceptions.RequestException:
                print(f'Could not reach node {node}, skipping')
                continue

            if response.status_code == 200:
                length = response.json()['length']
                chain = response.json()['chain']

                if length > max_length and self.valid_chain(chain):#checks if it is longer than current longest and that it is valid chain
                    max_length = length
                    new_chain = chain


        if new_chain:
            self.chain = new_chain
            return True

        return False



            

    
    @staticmethod
    def valid_proof(last_proof, proof): #verifies the proof by checking the hash of prev proof and current proof together yields digest with DIFFICULTY leading 0s
        guess = f'{last_proof}{proof}'.encode()
        guess_hash = hashlib.sha256(guess).hexdigest()
        
        return guess_hash[:DIFFICULTY] == "0" * DIFFICULTY



    @staticmethod
    def hash(block): #hashes a block
        block_string = json.dumps(block, sort_keys = True).encode() # serialises block contents
        return hashlib.sha256(block_string).hexdigest() #hashes block serialisation, gets digest in hex.
    

        
    @property
    def last_block(self): #returns last block in chain
        return self.chain[-1] 
    



app = Flask(__name__) #init node

node_identifier = str(uuid4()).replace('-','') #generates globally unique id for our node

blockchain = Blockchain()

@app.route('/mine', methods=['GET'])
def mine():
    #proof of work algorithm generates next proof.
    last_block = blockchain.last_block
    last_proof = last_block['proof']
    proof = blockchain.proof_of_work(last_proof)

    blockchain.new_transaction( #reward receival
            sender = "0", #0 indicates that this node mined the coin itself
            recipient = node_identifier,
            amount = 1
            )

    #forge new block by adding it to the chain

    previous_hash = blockchain.hash(last_block)
    block = blockchain.new_block(proof, previous_hash)

    response = {
            'message': "New Block Forged",
            'index': block['index'],
            'transactions': block['transactions'],
            'proof': block['proof'],
            'previous_hash': block['previous_hash']
            }


    return jsonify(response), 200




@app.route('/transactions/new', methods=['POST'])
def new_transaction():
    values = request.get_json(silent=True)

    required = ['sender', 'recipient', 'amount']
    if not isinstance(values, dict) or not all(k in values for k in required): #check that POSTed data is a JSON object with the required fields
        return 'Missing values', 400

    if values['sender'] == "0":
        return "Sender 0 is reserved for mining rewards", 400

    index = blockchain.new_transaction(values['sender'], values['recipient'], values['amount'])

    response = {'message': f'Transaction will be added to Block {index}'}

    return jsonify(response), 201


@app.route('/chain', methods=['GET'])
def full_chain():
    response = {
            'chain': blockchain.chain,
            'length': len(blockchain.chain)
            }
    return jsonify(response), 200





@app.route('/nodes/register', methods=['POST'])
def register_nodes():
    values = request.get_json()
    
    nodes = values.get('nodes')
    if nodes is None:
        return "Error: supply a list of valid nodes", 400

    for node in nodes:
        blockchain.register_node(node)

    response = {
            'message': 'New nodes have been added',
            'total_nodes': list(blockchain.nodes)
            }
    return jsonify(response), 201


@app.route('/nodes/resolve', methods = ['GET'])
def consensus():
    replaced = blockchain.resolve_conflicts()

    if replaced:
        response = {
                'message': 'Our chain was replaced',
                'new_chain': blockchain.chain
                }

    else:
        response = {
                'message': 'Our chain is authoritative',
                'new_chain': blockchain.chain
                }

    return jsonify(response), 200

if __name__ == '__main__':
    from argparse import ArgumentParser

    parser = ArgumentParser()
    parser.add_argument('-p', '--port', default=5000, type=int, help='port to listen on') #lets multiple nodes run on different ports
    parser.add_argument('-d', '--difficulty', default=DIFFICULTY, type=int, help='leading zeros required in a proof hash (1-64)')
    args = parser.parse_args()

    if not 1 <= args.difficulty <= 64: #a sha256 hex digest is 64 characters long
        parser.error('difficulty must be between 1 and 64')
    DIFFICULTY = args.difficulty

    app.run(host='0.0.0.0', port=args.port)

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


