# Curio - Autonomous Research Intelligence

An autonomous research intelligence agent that builds knowledge graphs, identifies key papers, detects research gaps, and generates literature reviews.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file:
```bash
cp .env.example .env
```

3. Add your API keys to `.env`:
- OpenAI API key
- Springer API key (optional)

4. Run the application:
```bash
python app.py
```

5. Open browser to `http://localhost:5000`

## Features

- Search across multiple trusted sources (Google Scholar, Springer, Microsoft Academic, arXiv)
- Upload and analyze PDF papers
- Build knowledge graphs of related research
- Identify key papers, trends, and clusters
- Detect research gaps and contradictions
- Generate comprehensive literature review reports

## Tech Stack

- Backend: Flask (Python)
- Frontend: Vanilla JavaScript
- Analysis: GPT OSS
- Sources: Google Scholar, Springer, Microsoft Academic, arXiv
