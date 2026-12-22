import os
from contextlib import contextmanager
from flask import Flask, jsonify, request, Response
import pymysql
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16384
VERSION = os.getenv('APP_VERSION', '1.0.0')
REQUESTS = Counter('cloudkart_http_requests_total', 'HTTP responses', ['method', 'route', 'status'])

@contextmanager
def database():
    conn = pymysql.connect(host=os.getenv('DB_HOST', '127.0.0.1'),
                           port=int(os.getenv('DB_PORT', '3306')),
                           user=os.environ['DB_USER'], password=os.environ['DB_PASSWORD'],
                           database=os.environ['DB_NAME'], charset='utf8mb4',
                           cursorclass=pymysql.cursors.DictCursor,
                           connect_timeout=3, read_timeout=3, write_timeout=3,
                           autocommit=False)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

@app.after_request
def count_response(response):
    route = request.url_rule.rule if request.url_rule else 'unknown'
    if route != '/metrics':
        REQUESTS.labels(request.method, route, str(response.status_code)).inc()
    return response

@app.errorhandler(pymysql.MySQLError)
def db_error(error):
    app.logger.warning('Database operation failed: %s', type(error).__name__)
    return jsonify(error='Database unavailable'), 503

@app.get('/healthz')
def health():
    return jsonify(status='ok')

@app.get('/readyz')
def ready():
    with database() as conn, conn.cursor() as cursor:
        cursor.execute('SELECT id FROM products LIMIT 1')
        cursor.execute('SELECT id FROM orders LIMIT 1')
    return jsonify(status='ready', database='connected')

@app.get('/version')
def version():
    return jsonify(version=VERSION)

@app.get('/metrics')
def metrics():
    return Response(generate_latest(), content_type=CONTENT_TYPE_LATEST)

@app.get('/api/products')
def products():
    with database() as conn, conn.cursor() as cursor:
        cursor.execute('SELECT id, name, price FROM products ORDER BY id')
        rows = cursor.fetchall()
    return jsonify(rows)

@app.get('/api/orders')
def orders():
    with database() as conn, conn.cursor() as cursor:
        cursor.execute('SELECT o.id, p.name AS product, o.quantity, o.total FROM orders o JOIN products p ON o.product_id=p.id ORDER BY o.id DESC LIMIT 100')
        rows = cursor.fetchall()
    return jsonify(rows)

@app.post('/api/orders')
def create_order():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error='A JSON object is required'), 400
    product_id, quantity = data.get('product_id'), data.get('quantity', 1)
    if type(product_id) is not int or type(quantity) is not int or not 1 <= product_id <= 2147483647 or not 1 <= quantity <= 20:
        return jsonify(error='Provide a valid product_id and quantity (1–20)'), 400
    with database() as conn, conn.cursor() as cursor:
        cursor.execute('SELECT price FROM products WHERE id=%s', (product_id,))
        product = cursor.fetchone()
        if not product:
            return jsonify(error='Product not found'), 404
        total = product['price'] * quantity
        cursor.execute('INSERT INTO orders(product_id, quantity, total) VALUES (%s,%s,%s)', (product_id, quantity, total))
        order_id = cursor.lastrowid
    return jsonify(id=order_id, product_id=product_id, quantity=quantity, total=total), 201
