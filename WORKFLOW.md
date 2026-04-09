# Curio - System Workflow

## Complete End-to-End Process

### 1. User Entry Point
**Landing Page (index.html)**
- User arrives at homepage
- Auth modal appears (login/signup)
- User enters any credentials (simulated auth)
- Modal closes, localStorage stores login state

### 2. Research Input
**Input Options:**
- **Option A**: Enter research topic in search box
- **Option B**: Upload PDF file
- **Option C**: Both topic + PDF

**Research Mode Selection:**
- Toggle button switches between LIGHT and DEEP modes
- Light: 3 sources, ~2000 words, faster
- Deep: 10 sources, ~3500 words, comprehensive

### 3. Analysis Initiation
**When "START ANALYSIS" clicked:**
1. FormData created with topic/PDF/type
2. POST request to `/api/analyze`
3. Backend generates unique analysis_id
4. User redirected to `/analysis/{analysis_id}`

### 4. Analysis Page Load
**Initial State:**
- Sidebar visible (locked chat, font controls, export)
- Loading animation with 6 agent steps
- Main content hidden
- Background process starts

### 5. Backend Processing Pipeline

#### Step 1: PDF Processing (if uploaded)
**Service: PDFService**
- Extract text from PDF using PyPDF2
- Extract metadata (title, author, pages)
- Summarize PDF content using Groq AI
- Use PDF title/summary as search topic if no topic provided

#### Step 2: Topic Elaboration
**Service: GroqService**
- AI elaborates on the research topic
- Creates better search queries
- Understands context and scope

#### Step 3: Multi-Source Search
**Service: ScraperService**
- **arXiv**: Academic papers (max_results based on mode)
- **Semantic Scholar**: Research papers with citations
- **Google Scholar**: Additional scholarly articles
- Collects: title, authors, year, abstract, URL, citations

**Results:**
- Light mode: 3 sources per database
- Deep mode: 10 sources per database

#### Step 4: Source Analysis
**Service: GroqService.analyze_sources()**
- AI analyzes collected papers
- Generates structured analysis:
  - Research Clusters (4-6 themes)
  - Key Papers (5-7 most influential)
  - What's Important (3-5 critical findings)
  - What's Missing (3-5 research gaps)
  - Recommended Reading Path (5-7 papers in order)
  - Debates and Contradictions

#### Step 5: Graph Generation
**AI-Powered Data Visualization**
1. AI generates historical data (2010-2025)
2. AI predicts future values (2026-2030)
3. Determines trend (increasing/decreasing)
4. Creates graph data with:
   - Historical values (white line)
   - Predicted values (green/red dashed line)
   - Confidence level
   - Reasoning

#### Step 6: Literature Review Generation
**Service: GroqService.generate_research_report()**

**4-Part Generation Process:**

**Part 1: Introduction & Background**
- Light: 600-800 words, 1500 tokens
- Deep: 1200-1500 words, 2500 tokens
- Covers: What, Why, History, Current state, Key concepts

**Part 2: Key Findings & Trends**
- Light: 400-500 words, 1000 tokens
- Deep: 700-900 words, 1800 tokens
- Covers: Discoveries, Breakthroughs, Directions, Patterns

**Part 3: Research Gaps & Debates**
- Light: 300-400 words, 800 tokens
- Deep: 500-700 words, 1500 tokens
- Covers: What's missing, Debates, Unresolved questions

**Part 4: Insights & Recommendations**
- Light: 300-400 words, 800 tokens
- Deep: 500-700 words, 1500 tokens
- Covers: Key insights, Decision guidance, Future directions

**Conversation Memory:**
- Each part builds on previous parts
- AI maintains context throughout
- No repetition between sections

### 6. Frontend Display Sequence

**Real-time Status Updates:**
- "Fetching from arXiv..."
- "Fetching from Semantic Scholar..."
- "Fetching from Google Scholar..."
- "Analyzing sources..."
- "Generating visualization..."
- "Generating literature review..."

**Agent Steps Animation:**
1. Initializing AI agent (2s) → Green checkmark
2. Searching research databases (3s) → Green checkmark
3. Analyzing paper abstracts (4s) → Green checkmark
4. Identifying key themes (3s) → Green checkmark
5. Generating insights (5s) → Green checkmark
6. Writing literature review (8s) → Green checkmark

**Content Display Order:**
1. **Topic Title & Research Type Badge**
2. **PDF Information** (if uploaded)
   - Metadata (title, author, pages)
   - Summary
3. **Research Analysis**
   - Research Clusters
   - Key Papers
   - What's Important
   - What's Missing
   - Recommended Reading Path
   - Debates and Contradictions
4. **Literature Review**
   - Introduction
   - Background
   - Key Findings
   - Research Trends
   - Research Gaps
   - Debates and Contradictions
   - Key Insights
   - Future Directions
   - Conclusion
5. **Data Visualization**
   - Interactive Chart.js graph
   - Historical + Predicted data
   - Trend analysis
   - Source information
6. **Sources List**
   - All papers with metadata
   - Clickable links to originals
   - Citations count

### 7. Post-Analysis Features

#### Chat with Curio
**Unlocked after analysis completes:**
1. Chat button becomes active in sidebar
2. User clicks to open modal (blurred background)
3. User asks questions about the research
4. AI responds with context-aware answers
5. Markdown formatting in responses
6. Conversation history maintained

**Backend: `/api/chat`**
- Receives: message, topic, context
- Uses: Groq GPT-OSS-20B
- Returns: Formatted markdown response

#### Sidebar Controls
**Font Size:**
- Increase/decrease (12px - 24px)
- Real-time adjustment

**Font Family:**
- Work Sans (default)
- Arial
- Georgia
- Times New Roman
- Courier New

**Export:**
- Print to PDF functionality
- Browser native print dialog

### 8. Technical Architecture

**Frontend Stack:**
- HTML5, CSS3, JavaScript
- Chart.js for graphs
- Marked.js for markdown rendering
- Font Awesome icons

**Backend Stack:**
- Python Flask
- Flask-CORS for API
- Groq API (GPT-OSS-20B model)

**Services:**
- PDFService: PyPDF2 for PDF processing
- GroqService: AI text generation
- ScraperService: Multi-source paper search

**Data Flow:**
```
User Input → Flask Route → Services → Groq AI → Response → Frontend Display
```

**State Management:**
- Server: In-memory dictionary (analysis_results)
- Client: localStorage for auth, variables for analysis data

### 9. Key Features

**Automated Research Thinking:**
- AI decides what sources to search
- AI determines what's important
- AI identifies what's missing
- AI suggests reading order
- AI generates actionable insights

**Intelligent Analysis:**
- Context-aware throughout process
- No repetition between sections
- Builds comprehensive understanding
- Provides decision guidance

**User Experience:**
- Real-time progress updates
- Visual feedback (animations, checkmarks)
- Clean, minimal design
- Responsive layout
- Interactive chat for follow-up questions

### 10. Performance Optimization

**Light Mode:**
- 3 sources per database
- ~2000 total words
- ~5100 total tokens
- Faster completion (~30-45 seconds)

**Deep Mode:**
- 10 sources per database
- ~3500 total words
- ~8300 total tokens
- Comprehensive analysis (~60-90 seconds)

**Token Management:**
- Condensed source summaries
- Conversation memory for context
- Optimized prompts
- Fallback mechanisms for errors

### 11. Error Handling

**Graceful Degradation:**
- If source search fails, continues with available sources
- If graph generation fails, skips visualization
- If AI response invalid, uses fallback data
- User-friendly error messages

**Retry Logic:**
- JSON parsing with multiple attempts
- Markdown code block cleaning
- Fallback sample data generation

---

## Summary Flow Diagram

```
Landing Page
    ↓
Auth Modal (Login/Signup)
    ↓
Research Input (Topic/PDF + Mode)
    ↓
Analysis Initiation
    ↓
Backend Processing:
  - PDF Extract (if uploaded)
  - Topic Elaboration
  - Multi-Source Search (arXiv, Semantic Scholar, Google Scholar)
  - Source Analysis (Clusters, Key Papers, Gaps, Reading Path)
  - Graph Generation (Historical + Predictions)
  - Literature Review (4 parts with memory)
    ↓
Frontend Display:
  - Real-time Status Updates
  - Agent Steps Animation
  - Content Sections (Analysis → Review → Graph → Sources)
    ↓
Post-Analysis:
  - Chat Unlocked
  - Font Controls Active
  - Export Available
    ↓
User Interaction:
  - Ask Questions via Chat
  - Adjust Display Settings
  - Export to PDF
```

---

**Total Processing Time:**
- Light Mode: ~30-45 seconds
- Deep Mode: ~60-90 seconds

**Output Quality:**
- Comprehensive research landscape understanding
- Actionable insights and recommendations
- Clear reading pathway
- Identified gaps and opportunities
- Decision guidance for next steps
