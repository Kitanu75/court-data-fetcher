# Simple unit tests for Flask app endpoints
import pytest
from src.app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_home(client):
    resp = client.get('/')
    assert resp.status_code == 200
    assert b'Case Status' in resp.data

def test_case_types(client):
    resp = client.get('/playwright-case-types')
    assert resp.status_code == 200
    assert b'case_types' in resp.data

def test_invalid_search(client):
    resp = client.post('/playwright-case-search', json={
        'case_type': 'INVALID', 'case_number': '0', 'case_year': '1900'
    })
    assert resp.status_code == 200
    assert b'success' in resp.data
