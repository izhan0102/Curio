# Curio - Proposed Solution Brief

## Problem Statement
Researchers spend weeks manually connecting papers, identifying trends, and understanding research landscapes. Existing tools only visualize connections but don't generate insights or guide decisions.

## Our Solution
**Curio** is an autonomous research intelligence agent that transforms weeks of literature review into minutes of automated analysis.

## How It Works

### 1. Input
- Research topic or paper title
- PDF upload (optional)
- Research depth selection (Light/Deep)

### 2. Autonomous Processing
The system automatically:
- **Searches** multiple trusted sources (arXiv, Semantic Scholar, Google Scholar)
- **Extracts** and summarizes PDF content
- **Analyzes** relationships between papers
- **Identifies** research clusters, key papers, and debates
- **Generates** data visualizations when relevant
- **Produces** comprehensive literature review

### 3. Output - Complete Research Intelligence

#### Research Analysis
- **Research Clusters**: 4-6 main topic themes with detailed descriptions
- **Key Papers**: 5-7 most influential papers with contribution analysis
- **Debates & Contradictions**: Ongoing controversies and conflicting findings

#### Data Visualization
- AI-powered graph generation based on topic relevance
- Trend analysis and statistical visualizations
- Real data scraped from trusted sources

#### Literature Review (3000-4000 words)
- **Introduction**: Comprehensive topic overview (1200-1500 words)
- **Background**: Historical context and evolution
- **Key Findings**: Major discoveries and breakthroughs (700-900 words)
- **Research Trends**: Current directions and patterns
- **Debates & Contradictions**: Detailed analysis of disagreements (500-700 words)
- **Future Directions**: Promising research areas (500-700 words)
- **Conclusion**: Synthesis and insights

#### Sources
- Complete bibliography with abstracts
- Direct links to papers
- Citation counts and metadata

## Key Differentiators

### 1. Autonomous Decision Making
- System decides what to search, when to stop, and how to present
- No manual curation needed
- Intelligent source selection

### 2. Deep Analysis, Not Just Aggregation
- Identifies contradictions between papers
- Detects research gaps
- Synthesizes insights across sources

### 3. Publication-Quality Output
- Academic writing style
- Properly structured sections
- Markdown formatting with proper citations

### 4. Real-Time Status Updates
- Live progress tracking
- Transparent processing steps
- User knows exactly what's happening

### 5. Adaptive Depth
- Light mode: 5 sources, concise analysis
- Deep mode: 10+ sources, comprehensive review

## Technology Stack

### Backend
- **Flask**: Web framework
- **Groq API (GPT-OSS-20B)**: AI analysis and generation
- **PyPDF2**: PDF text extraction
- **BeautifulSoup**: Web scraping

### Data Sources
- arXiv API
- Semantic Scholar API
- Google Scholar (via scholarly)
- Google Search (for statistical data)

### Visualization
- **Matplotlib**: Graph generation
- Dynamic chart creation based on AI analysis

### Frontend
- Vanilla JavaScript
- Marked.js for markdown rendering
- Clean, minimal dark UI

## Innovation

### 1. Conversational Memory
- Multi-part report generation with context retention
- AI remembers previous sections to avoid repetition
- Coherent narrative across 4 separate generation steps

### 2. Intelligent Graph Generation
- AI determines if visualization adds value
- Scrapes real data from web
- Generates publication-ready charts

### 3. Structured Intelligence
- Not just "here are papers"
- Complete understanding of research landscape
- Actionable insights for researchers

## Impact

### Time Saved
- Manual review: 2-4 weeks
- Curio: 2-5 minutes
- **95%+ time reduction**

### Quality
- Comprehensive coverage across multiple sources
- Identifies patterns humans might miss
- Structured, academic-quality output

### Accessibility
- Makes literature review accessible to students
- Helps researchers quickly understand new fields
- Democratizes research intelligence

## Future Enhancements
- Knowledge graph visualization (interactive)
- Citation network analysis
- Collaboration features
- Export to LaTeX/Word
- Integration with reference managers (Zotero, Mendeley)
- Multi-language support

## Conclusion
Curio doesn't just find papers—it understands research. It's the difference between a search engine and a research assistant. By automating the intellectual work of synthesis and analysis, Curio lets researchers focus on what matters: advancing knowledge.
