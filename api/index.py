"""
Italian Word Frequency Lookup API
Uses wordfreq library for corpus-based frequency data
Vercel Serverless Function Format
"""

from wordfreq import zipf_frequency
import json


def handler(request):
    """
    Vercel serverless function handler

    Args:
        request: Vercel request object with .args for query parameters

    Returns:
        dict: JSON response
    """

    # Get word parameter from query string
    word = request.args.get('word', '').strip().lower()

    if not word:
        return {
            'error': 'Missing required parameter: word',
            'status': 400
        }, 400

    try:
        # Get Zipf frequency score (0-7 scale, 7 = most common)
        zipf = zipf_frequency(word, 'it')

        # If Zipf < 2.0, word is not reliably in corpus
        if zipf < 2.0:
            return {
                'word': word,
                'found': False,
                'zipfScore': round(zipf, 2),
                'message': 'Word not found in corpus (Zipf < 2.0)'
            }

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
        return {
            'word': word,
            'found': True,
            'zipfScore': round(zipf, 2),
            'frequencyRank': rank,
            'frequencyBand': band,
            'corpusSource': 'wordfreq (multi-corpus: Wikipedia, SUBTLEX, OpenSubtitles, News, Books, Web)',
            'confidence': 0.95  # High confidence for corpus-based data
        }

    except Exception as e:
        return {
            'error': f'Error processing request: {str(e)}',
            'status': 500
        }, 500
