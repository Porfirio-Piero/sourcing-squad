from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import os
import uuid
from datetime import datetime
import json

app = Flask(__name__)
CORS(app)

DB_PATH = os.path.join(os.path.dirname(__file__), 'sourcing_squad.db')

def init_db():
    """Initialize the database with tables."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Products table
    c.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT,
            specs TEXT,
            target_price REAL,
            target_quantity INTEGER,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Suppliers table
    c.execute('''
        CREATE TABLE IF NOT EXISTS suppliers (
            id TEXT PRIMARY KEY,
            alibaba_id TEXT UNIQUE,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            whatsapp TEXT,
            rating REAL,
            years_active INTEGER,
            response_rate REAL,
            notes TEXT,
            tags TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Sourcing jobs table
    c.execute('''
        CREATE TABLE IF NOT EXISTS sourcing_jobs (
            id TEXT PRIMARY KEY,
            product_id TEXT NOT NULL,
            status TEXT DEFAULT 'draft',
            rfq_template TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            rfq_sent_at TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    # Job suppliers junction table
    c.execute('''
        CREATE TABLE IF NOT EXISTS job_suppliers (
            job_id TEXT NOT NULL,
            supplier_id TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            FOREIGN KEY (job_id) REFERENCES sourcing_jobs (id),
            FOREIGN KEY (supplier_id) REFERENCES suppliers (id),
            PRIMARY KEY (job_id, supplier_id)
        )
    ''')
    
    # Quotes table
    c.execute('''
        CREATE TABLE IF NOT EXISTS quotes (
            id TEXT PRIMARY KEY,
            job_id TEXT NOT NULL,
            supplier_id TEXT NOT NULL,
            unit_price REAL,
            moq INTEGER,
            lead_time_days INTEGER,
            shipping_cost REAL,
            payment_terms TEXT,
            notes TEXT,
            received_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (job_id) REFERENCES sourcing_jobs (id),
            FOREIGN KEY (supplier_id) REFERENCES suppliers (id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Database initialized")

# Initialize database on startup
init_db()

# Helper to convert row to dict
def row_to_dict(cursor, row):
    return {col[0]: row[i] for i, col in enumerate(cursor.description)}

# ==================== PRODUCTS ====================

@app.route('/api/products', methods=['GET'])
def get_products():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = lambda c, r: row_to_dict(c, r)
    c = conn.cursor()
    c.execute('SELECT * FROM products ORDER BY created_at DESC')
    products = c.fetchall()
    conn.close()
    return jsonify(products)

@app.route('/api/products', methods=['POST'])
def create_product():
    data = request.json
    product_id = str(uuid.uuid4())
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO products (id, name, category, specs, target_price, target_quantity, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        product_id,
        data.get('name'),
        data.get('category'),
        json.dumps(data.get('specs', {})),
        data.get('target_price'),
        data.get('target_quantity'),
        data.get('notes')
    ))
    conn.commit()
    conn.close()
    
    return jsonify({'id': product_id, 'message': 'Product created'}), 201

@app.route('/api/products/<id>', methods=['GET'])
def get_product(id):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = lambda c, r: row_to_dict(c, r)
    c = conn.cursor()
    c.execute('SELECT * FROM products WHERE id = ?', (id,))
    product = c.fetchone()
    conn.close()
    
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    product['specs'] = json.loads(product['specs']) if product['specs'] else {}
    return jsonify(product)

# ==================== SUPPLIERS ====================

@app.route('/api/suppliers', methods=['GET'])
def get_suppliers():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = lambda c, r: row_to_dict(c, r)
    c = conn.cursor()
    c.execute('SELECT * FROM suppliers ORDER BY name')
    suppliers = c.fetchall()
    conn.close()
    return jsonify(suppliers)

@app.route('/api/suppliers', methods=['POST'])
def create_supplier():
    data = request.json
    supplier_id = str(uuid.uuid4())
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO suppliers (id, alibaba_id, name, email, phone, whatsapp, rating, years_active, response_rate, notes, tags)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        supplier_id,
        data.get('alibaba_id'),
        data.get('name'),
        data.get('email'),
        data.get('phone'),
        data.get('whatsapp'),
        data.get('rating'),
        data.get('years_active'),
        data.get('response_rate'),
        data.get('notes'),
        json.dumps(data.get('tags', []))
    ))
    conn.commit()
    conn.close()
    
    return jsonify({'id': supplier_id, 'message': 'Supplier created'}), 201

# ==================== SOURCING JOBS ====================

@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = lambda c, r: row_to_dict(c, r)
    c = conn.cursor()
    c.execute('''
        SELECT sj.*, p.name as product_name 
        FROM sourcing_jobs sj
        JOIN products p ON sj.product_id = p.id
        ORDER BY sj.created_at DESC
    ''')
    jobs = c.fetchall()
    conn.close()
    return jsonify(jobs)

@app.route('/api/jobs', methods=['POST'])
def create_job():
    data = request.json
    job_id = str(uuid.uuid4())
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO sourcing_jobs (id, product_id, status, rfq_template)
        VALUES (?, ?, ?, ?)
    ''', (
        job_id,
        data.get('product_id'),
        'draft',
        data.get('rfq_template', '')
    ))
    
    # Add suppliers to job
    for supplier_id in data.get('supplier_ids', []):
        c.execute('''
            INSERT INTO job_suppliers (job_id, supplier_id, status)
            VALUES (?, ?, ?)
        ''', (job_id, supplier_id, 'pending'))
    
    conn.commit()
    conn.close()
    
    return jsonify({'id': job_id, 'message': 'Job created'}), 201

@app.route('/api/jobs/<job_id>/suppliers', methods=['GET'])
def get_job_suppliers(job_id):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = lambda c, r: row_to_dict(c, r)
    c = conn.cursor()
    c.execute('''
        SELECT s.*, js.status as job_status
        FROM suppliers s
        JOIN job_suppliers js ON s.id = js.supplier_id
        WHERE js.job_id = ?
    ''', (job_id,))
    suppliers = c.fetchall()
    conn.close()
    return jsonify(suppliers)

@app.route('/api/jobs/<job_id>/send-rfq', methods=['POST'])
def send_rfq(job_id):
    # In MVP: mark as sent, generate emails
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        UPDATE sourcing_jobs SET status = ?, rfq_sent_at = ? WHERE id = ?
    ''', ('rfq_sent', datetime.now().isoformat(), job_id))
    c.execute('''
        UPDATE job_suppliers SET status = ? WHERE job_id = ?
    ''', ('rfq_sent', job_id))
    conn.commit()
    conn.close()
    return jsonify({'message': 'RFQs marked as sent'})

# ==================== QUOTES ====================

@app.route('/api/jobs/<job_id>/quotes', methods=['GET'])
def get_quotes(job_id):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = lambda c, r: row_to_dict(c, r)
    c = conn.cursor()
    c.execute('''
        SELECT q.*, s.name as supplier_name, s.rating as supplier_rating
        FROM quotes q
        JOIN suppliers s ON q.supplier_id = s.id
        WHERE q.job_id = ?
        ORDER BY q.unit_price ASC
    ''', (job_id,))
    quotes = c.fetchall()
    conn.close()
    return jsonify(quotes)

@app.route('/api/jobs/<job_id>/quotes', methods=['POST'])
def create_quote(job_id):
    data = request.json
    quote_id = str(uuid.uuid4())
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO quotes (id, job_id, supplier_id, unit_price, moq, lead_time_days, shipping_cost, payment_terms, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        quote_id,
        job_id,
        data.get('supplier_id'),
        data.get('unit_price'),
        data.get('moq'),
        data.get('lead_time_days'),
        data.get('shipping_cost'),
        data.get('payment_terms'),
        data.get('notes')
    ))
    conn.commit()
    conn.close()
    
    return jsonify({'id': quote_id, 'message': 'Quote recorded'}), 201

# Comparison endpoint
@app.route('/api/jobs/<job_id>/comparison', methods=['GET'])
def get_comparison(job_id):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = lambda c, r: row_to_dict(c, r)
    c = conn.cursor()
    
    # Get product details
    c.execute('''
        SELECT p.* FROM products p
        JOIN sourcing_jobs sj ON p.id = sj.product_id
        WHERE sj.id = ?
    ''', (job_id,))
    product = c.fetchone()
    
    # Get quotes with supplier info
    c.execute('''
        SELECT q.*, s.name as supplier_name, s.rating as supplier_rating
        FROM quotes q
        JOIN suppliers s ON q.supplier_id = s.id
        WHERE q.job_id = ?
        ORDER BY (COALESCE(q.unit_price, 0) + COALESCE(q.shipping_cost, 0)) ASC
    ''', (job_id,))
    quotes = c.fetchall()
    
    conn.close()
    
    # Calculate landed cost for each quote
    for q in quotes:
        target_qty = product.get('target_quantity', 1)
        q['landed_cost_total'] = (q.get('unit_price', 0) * target_qty) + q.get('shipping_cost', 0)
        q['landed_cost_per_unit'] = q['landed_cost_total'] / target_qty if target_qty > 0 else 0
    
    return jsonify({
        'product': product,
        'quotes': quotes
    })

# ==================== HEALTH ====================

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
