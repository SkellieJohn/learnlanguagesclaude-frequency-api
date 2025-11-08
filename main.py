"""
Italian Word Frequency Lookup API
Railway Deployment - Flask Server
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from wordfreq import zipf_frequency
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

@app.route('/')
def home():
    """API documentation"""
    return jsonify({
        'name': 'Italian Word Frequency API',
        'version': '1.0.0',
        'endpoint': '/api/frequency',
        'usage': '/api/frequency?word=casa',
        'description': 'Corpus-based Italian word frequency lookup using wordfreq library'
    })

@app.route('/api/frequency')
def get_frequency():
    """Get frequency data for an Italian word"""

    # Get word parameter from query string
    word = request.args.get('word', '').strip().lower()

    if not word:
        return jsonify({
            'error': 'Missing required parameter: word',
            'status': 400
        }), 400

    try:
        # Get Zipf frequency score (0-7 scale, 7 = most common)
        zipf = zipf_frequency(word, 'it')

        # If Zipf < 2.0, word is not reliably in corpus
        if zipf < 2.0:
            return jsonify({
                'word': word,
                'found': False,
                'zipfScore': round(zipf, 2),
                'message': 'Word not found in corpus (Zipf < 2.0)'
            })

        # Convert Zipf to approximate frequency rank
        # Zipf 7 ≈ rank 1, Zipf 0 ≈ rank 10M
        rank = int(10 ** (7 - zipf))

        # Derive frequency band from Zipf score
        if zipf >= 6.0:
            band = 'VERY_COMMON'      # Top 1000
        elif zipf >= 5.0:
            band = 'COMMON'            # 1K-10K
        elif zipf >= 4.0:
            band = 'UNCOMMON'          # 10K-100K
        elif zipf >= 3.0:
            band = 'RARE'              # 100K-1M
        else:
            band = 'VERY_RARE'         # 1M+

        # Return corpus data
        return jsonify({
            'word': word,
            'found': True,
            'zipfScore': round(zipf, 2),
            'frequencyRank': rank,
            'frequencyBand': band,
            'corpusSource': 'wordfreq (multi-corpus: Wikipedia, SUBTLEX, OpenSubtitles, News, Books, Web)',
            'confidence': 0.95  # High confidence for corpus-based data
        })

    except Exception as e:
        return jsonify({
            'error': f'Error processing request: {str(e)}',
            'status': 500
        }), 500

if __name__ == '__main__':
    # Railway sets PORT environment variable
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port)
