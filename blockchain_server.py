import hashlib
import json
from datetime import datetime
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os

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

print("\n" + "="*60)
print("  SMART SHELF BLOCKCHAIN - Initializing...")
print("="*60)

blockchain.register_product("PROD001", "Gucci Handbag", "Gucci SpA")
blockchain.register_product("PROD002", "Rolex Submariner Watch", "Rolex SA")

print("\nRegistered Products:")
for pid, pdata in blockchain.products.items():
    print(f"  * {pid}: {pdata['name']} ({pdata['manufacturer']})")

print("\n" + "="*60)
print("  Blockchain Server Starting...")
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
            a { color: #667eea; text-decoration: none; font-weight: bold; }
            .button {
                display: inline-block;
                background: #667eea;
                color: white !important;
                padding: 15px 30px;
                border-radius: 5px;
                margin: 10px 5px;
                text-decoration: none;
            }
            .button:hover { background: #5568d3; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔗 Smart Shelf Blockchain API</h1>
            <p>Distributed Ledger Technology for Anti-Counterfeit System</p>
            
            <h3>Quick Access:</h3>
            <a href="/consumer" class="button">📱 Consumer App</a>
            <a href="/blockchain" class="button">⛓️ View Blockchain</a>
            
            <h3>System Status:</h3>
            <p>✅ Blockchain: Active<br>
            ✅ CORS: Enabled<br>
            📊 Total Blocks: """ + str(len(blockchain.chain)) + """<br>
            📦 Registered Products: """ + str(len(blockchain.products)) + """</p>
        </div>
    </body>
    </html>
    """

@app.route('/consumer')
def serve_consumer_app():
    """Serve the consumer verification app"""
    try:
        # Try to read the HTML file
        with open('consumer_app.html', 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        # Replace localhost API URL with current origin
        html_content = html_content.replace(
            "const API_URL = 'http://localhost:5000'",
            "const API_URL = window.location.origin"
        )
        
        # Also check for this pattern
        html_content = html_content.replace(
            "fetch('http://localhost:5000/verify'",
            "fetch(window.location.origin + '/verify'"
        )
        
        return html_content
        
    except FileNotFoundError:
        return """
        <html>
        <head><title>Error</title></head>
        <body style="font-family: Arial; padding: 50px; text-align: center;">
            <h1>❌ Error</h1>
            <p><strong>consumer_app.html not found</strong></p>
            <p>Make sure the file is uploaded to GitHub in the same directory as blockchain_server.py</p>
            <hr>
            <p><a href="/">← Back to Home</a></p>
        </body>
        </html>
        """, 404

@app.route('/blockchain', methods=['GET'])
def get_blockchain():
    """Return complete blockchain data"""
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

@app.route('/verify', methods=['POST', 'OPTIONS'])
def verify_product():
    """Verify product authenticity"""
    # Handle preflight request
    if request.method == 'OPTIONS':
        return '', 200
    
    data = request.get_json()
    
    if not data or 'product_id' not in data:
        return jsonify({
            "success": False,
            "message": "Missing product_id in request"
        }), 400
    
    product_id = data['product_id']
    result = blockchain.verify_product(product_id)
    
    print(f"\n[VERIFICATION] {product_id} -> {'AUTHENTIC' if result.get('is_authentic') else 'COUNTERFEIT'}")
    
    return jsonify(result)

@app.route('/register', methods=['POST'])
def register_product():
    """Register new product"""
    data = request.get_json()
    
    if not data or 'product_id' not in data or 'name' not in data or 'manufacturer' not in data:
        return jsonify({
            "success": False,
            "message": "Missing required fields"
        }), 400
    
    result = blockchain.register_product(
        data['product_id'],
        data['name'],
        data['manufacturer']
    )
    
    return jsonify(result)

@app.route('/log', methods=['POST'])
def log_event():
    """Log product event"""
    data = request.get_json()
    
    if not data or 'product_id' not in data or 'event_type' not in data or 'location' not in data:
        return jsonify({
            "success": False,
            "message": "Missing required fields"
        }), 400
    
    result = blockchain.log_event(
        data['product_id'],
        data['event_type'],
        data['location']
    )
    
    return jsonify(result)

@app.route('/stats')
def get_stats():
    """Get system statistics"""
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
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, port=port, host='0.0.0.0')
