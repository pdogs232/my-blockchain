my-blockchain

This is a small project that I have been working on in order to learn about how a blockchain works and potential applications of blockchain technology in real-world systems. Additionally, it improved my understanding of Flask, Python (Python Virtual Environments especially). The code is based on a tutorial from Daniel van Flymen @ https://hackernoon.com/learn-blockchains-by-building-one-117428612f46

my-blockchain utilises a simple Flask webapp structure to represent a node in a blockchain configuration. Multiple instances of the program can be initiated to with different ports represent several nodes, and features registration, chain validation and consensus between nodes. Nodes can mine blocks at a set difficulty which can be varied through the -d execution option (higher difficulty = longer mining time) which essentially just defines how many leading zeros required in the proof hash.

This is a very simple implementation, and has many integrity flaws such as:

- no transaction signatures, so anyone can send as anyone
- no balance checks
- transactions inside received blocks aren't checked by valid_chain
- transactions aren't broadcast to other nodes
- the chain is only kept in memory and lost on restart
- the proof of work doesn't use the block's contents

which I intend on addressing in future updates.

Refer to QUICKSTART.txt for setup and usage.
