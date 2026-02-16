import hashlib
import json
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ================================================
# BLOCKCHAIN CLASS
# ================================================
class Block:
    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()
    
    def calculate_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "timestamp": str(self.timestamp),
            "data": self.data,
            "previous_hash": self.previous_hash
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]
        self.products = {}
    
    def create_genesis_block(self):
        return Block(0, datetime.now(), "Genesis Block - Smart Shelf System Initialized", "0")
    
    def get_latest_block(self):
        return self.chain[-1]
    
    def add_block(self, data):
        new_block = Block(
            len(self.chain),
            datetime.now(),
            data,
            self.get_latest_block().hash
        )
        self.chain.append(new_block)
        return new_block
    
    def register_product(self, product_id, name, manufacturer):
        if product_id in self.products:
            return {"success": False, "message": "Product already registered"}
        
        product_data = {
            "product_id": product_id,
            "name": name,
            "manufacturer": manufacturer,
            "is_authentic": True,
            "registered_at": str(datetime.now()),
            "status": "REGISTERED"
        }
        
        self.products[product_id] = product_data
        block = self.add_block({
            "type": "PRODUCT_REGISTRATION",
            "product": product_data
        })
        
        return {
            "success": True,
            "message": "Product registered successfully",
            "block_hash": block.hash,
            "block_number": block.index,
            "product": product_data
        }
    
    def verify_product(self, product_id):
        if product_id not in self.products:
            block = self.add_block({
                "type": "VERIFICATION_FAILED",
                "product_id": product_id,
                "timestamp": str(datetime.now()),
                "reason": "Product not found in registry"
            })
            
            return {
                "success": False,
                "is_authentic": False,
                "message": "Product not found in blockchain",
                "block_hash": block.hash
            }
        
        product = self.products[product_id]
        block = self.add_block({
            "type": "VERIFICATION_QUERY",
            "product_id": product_id,
            "timestamp": str(datetime.now()),
            "result": "VERIFIED"
        })
        
        return {
            "success": True,
            "is_authentic": product["is_authentic"],
            "product": product,
            "block_hash": block.hash,
            "block_number": block.index
        }
    
    def log_event(self, product_id, event_type, location):
        if product_id not in self.products:
            return {"success": False, "message": "Product not found"}
        
        event_data = {
            "product_id": product_id,
            "event_type": event_type,
            "location": location,
            "timestamp": str(datetime.now())
        }
        
        block = self.add_block({
            "type": "PRODUCT_EVENT",
            "event": event_data
        })
        
        return {
            "success": True,
            "message": "Event logged successfully",
            "block_hash": block.hash,
            "block_number": block.index
        }

# ================================================
# INITIALIZE BLOCKCHAIN
# ================================================
blockchain = Blockchain()

# Pre-register products (simulating manufacturer registration)
print("\n" + "="*60)
print("  SMART SHELF BLOCKCHAIN - Initializing...")
print("="*60)

blockchain.register_product("PROD001", "Gucci Handbag", "Gucci SpA")
blockchain.register_product("PROD002", "Rolex Submariner Watch", "Rolex SA")
# PROD003 intentionally NOT registered (to simulate counterfeit)

print("\nRegistered Products:")
for pid, pdata in blockchain.products.items():
    print(f"  * {pid}: {pdata['name']} ({pdata['manufacturer']})")

print("\n" + "="*60)
print("  Blockchain Server Starting...")
print("  Access at: http://localhost:5000")
print("="*60 + "\n")

# ================================================
# API ROUTES
# ================================================

@app.route('/')
def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Smart Shelf Blockchain API</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 800px;
                margin: 50px auto;
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            }
            .container {
                background: white;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            }
            h1 { color: #333; }
            h3 { color: #667eea; margin-top: 30px; }
            .endpoint {
                background: #f5f5f5;
                padding: 15px;
                margin: 10px 0;
                border-radius: 5px;
                border-left: 4px solid #667eea;
            }
            .method {
                display: inline-block;
                padding: 3px 8px;
                border-radius: 3px;
                font-weight: bold;
                margin-right: 10px;
            }
            .get { background: #28a745; color: white; }
            .post { background: #007bff; color: white; }
            code {
                background: #e9ecef;
                padding: 2px 6px;
                border-radius: 3px;
                font-family: monospace;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔗 Smart Shelf Blockchain API</h1>
            <p>Distributed Ledger Technology for Anti-Counterfeit System</p>
            
            <h3>Available Endpoints:</h3>
            
            <div class="endpoint">
                <span class="method get">GET</span>
                <code>/blockchain</code><br>
                View entire blockchain and registered products
            </div>
            
            <div class="endpoint">
                <span class="method post">POST</span>
                <code>/verify</code><br>
                Verify product authenticity<br>
                Body: <code>{"product_id": "PROD001"}</code>
            </div>
            
            <div class="endpoint">
                <span class="method post">POST</span>
                <code>/register</code><br>
                Register new product<br>
                Body: <code>{"product_id": "...", "name": "...", "manufacturer": "..."}</code>
            </div>
            
            <div class="endpoint">
                <span class="method post">POST</span>
                <code>/log</code><br>
                Log product event<br>
                Body: <code>{"product_id": "...", "event_type": "...", "location": "..."}</code>
            </div>
            
            <h3>Quick Links:</h3>
            <ul>
                <li><a href="/blockchain">View Blockchain</a></li>
                <li><a href="/stats">System Statistics</a></li>
            </ul>
            
            <h3>System Status:</h3>
            <p>✅ Blockchain: Active<br>
            ✅ Consensus: PBFT<br>
            ✅ Network: Operational<br>
            📊 Total Blocks: """ + str(len(blockchain.chain)) + """<br>
            📦 Registered Products: """ + str(len(blockchain.products)) + """</p>
        </div>
    </body>
    </html>
    """

@app.route('/blockchain', methods=['GET'])
def get_blockchain():
    chain_data = []
    for block in blockchain.chain:
        chain_data.append({
            "index": block.index,
            "timestamp": str(block.timestamp),
            "data": block.data,
            "hash": block.hash,
            "previous_hash": block.previous_hash
        })
    
    return jsonify({
        "length": len(chain_data),
        "chain": chain_data,
        "registered_products": blockchain.products
    })

@app.route('/verify', methods=['POST'])
def verify_product():
    data = request.get_json()
    
    if not data or 'product_id' not in data:
        return jsonify({
            "success": False,
            "message": "Missing product_id in request"
        }), 400
    
    product_id = data['product_id']
    result = blockchain.verify_product(product_id)
    
    print(f"\n[VERIFICATION REQUEST] Product ID: {product_id}")
    print(f"[RESULT] {'AUTHENTIC' if result['is_authentic'] else 'COUNTERFEIT'}")
    
    return jsonify(result)

@app.route('/register', methods=['POST'])
def register_product():
    data = request.get_json()
    
    if not data or 'product_id' not in data or 'name' not in data or 'manufacturer' not in data:
        return jsonify({
            "success": False,
            "message": "Missing required fields: product_id, name, manufacturer"
        }), 400
    
    result = blockchain.register_product(
        data['product_id'],
        data['name'],
        data['manufacturer']
    )
    
    print(f"\n[REGISTRATION] {data['product_id']} - {data['name']}")
    
    return jsonify(result)

@app.route('/log', methods=['POST'])
def log_event():
    data = request.get_json()
    
    if not data or 'product_id' not in data or 'event_type' not in data or 'location' not in data:
        return jsonify({
            "success": False,
            "message": "Missing required fields: product_id, event_type, location"
        }), 400
    
    result = blockchain.log_event(
        data['product_id'],
        data['event_type'],
        data['location']
    )
    
    print(f"\n[EVENT LOG] {data['product_id']} - {data['event_type']} @ {data['location']}")
    
    return jsonify(result)

@app.route('/stats', methods=['GET'])
def get_stats():
    return jsonify({
        "total_blocks": len(blockchain.chain),
        "total_products": len(blockchain.products),
        "latest_block": {
            "index": blockchain.get_latest_block().index,
            "hash": blockchain.get_latest_block().hash,
            "timestamp": str(blockchain.get_latest_block().timestamp)
        }
    })

# ================================================
# RUN SERVER
# ================================================
# if __name__ == '__main__':
#     app.run(debug=True, port=5000, host='0.0.0.0')

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, port=port, host='0.0.0.0')