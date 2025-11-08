# Italian Word Frequency API

Standalone Python API for corpus-based Italian word frequency lookup.

## Endpoint

`GET /api?word={word}`

## Response

```json
{
  "word": "casa",
  "found": true,
  "zipfScore": 5.88,
  "frequencyRank": 13,
  "frequencyBand": "COMMON",
  "corpusSource": "wordfreq (multi-corpus: Wikipedia, SUBTLEX, OpenSubtitles, News, Books, Web)",
  "confidence": 0.95
}
```

## Deployment

```bash
vercel --prod
```

## Used By

- **learnlanguagesclaude** (main Next.js app)
- n8n workflow: `WF-DISCOVER-FREQUENCY`
