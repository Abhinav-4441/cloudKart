"""Run against a dedicated lab deployment; creates one synthetic order."""
import json
import sys
from urllib.request import urlopen, Request
from urllib.error import HTTPError
base = (sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8000').rstrip('/')
def call(path, data=None):
    request = Request(base+path, data=None if data is None else json.dumps(data).encode(), headers={'Content-Type':'application/json'})
    with urlopen(request, timeout=10) as response:
        return response.status, json.load(response)
assert call('/healthz')[0] == 200
assert call('/readyz')[0] == 200
assert call('/version')[1]['version']
products = call('/api/products')[1]
assert products, 'No seed products'
status, order = call('/api/orders', {'product_id':products[0]['id'], 'quantity':1})
assert status == 201
assert any(row['id']==order['id'] for row in call('/api/orders')[1])
try:
    call('/api/orders', {'product_id':products[0]['id'], 'quantity':0})
except HTTPError as error:
    assert error.code==400
else:
    raise AssertionError('Invalid quantity accepted')
print(f"PASS: health, readiness, version, products, order persistence (id={order['id']}), validation")
