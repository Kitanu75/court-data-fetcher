
from flask import Flask, request, jsonify, send_from_directory
import os

app = Flask(__name__)


# Import database session and model
from database import SessionLocal
from database.models import SearchHistory
from services.court_scraper_playwright import search_case_playwright, get_case_types

# Endpoint to get all case types dynamically
@app.route('/playwright-case-types', methods=['GET'])
def playwright_case_types():
    try:
        case_types = get_case_types()
        return jsonify({'success': True, 'case_types': case_types})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/playwright-case-search', methods=['POST'])
def playwright_case_search():
    data = request.get_json()
    case_type = data.get('case_type')
    case_number = data.get('case_number')
    case_year = data.get('case_year')
    user_ip = request.remote_addr
    db = SessionLocal()
    try:
        result = search_case_playwright(case_type, case_number, case_year)
        # Log the search and raw response (as string)
        raw_response = str(result.get('html', ''))
        entry = SearchHistory(
            case_type=case_type,
            case_number=case_number,
            case_year=case_year,
            raw_response=raw_response,
            user_ip=user_ip
        )
        db.add(entry)
        db.commit()
        return jsonify(result)
    except Exception as e:
        db.rollback()
        err_msg = str(e)
        # Custom user-friendly error for timeout/network
        if 'Timeout' in err_msg or 'timed out' in err_msg or 'net::ERR' in err_msg or 'Navigation' in err_msg:
            user_msg = 'Something went wrong. Please check your internet connection and try again.'
        else:
            user_msg = 'Something went wrong. Please try again.'
        return jsonify({'success': False, 'error': user_msg})
    finally:
        db.close()

@app.route('/')
def serve_form():
    return send_from_directory('static', 'playwright_case_form.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('static', path)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
