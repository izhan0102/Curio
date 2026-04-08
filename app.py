from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
import json
import uuid
from services.pdf_service import PDFService
from services.groq_service import GroqService
from services.scraper_service import ScraperService

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Store analysis results in memory (use database in production)
analysis_results = {}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/analyze', methods=['POST'])
def analyze():
    try:
        topic = request.form.get('topic', '').strip()
        file = request.files.get('pdf')
        research_type = request.form.get('type', 'light')
        
        if not topic and not file:
            return jsonify({'error': 'Please provide a research topic or upload a PDF'}), 400
        
        # Generate unique analysis ID
        analysis_id = str(uuid.uuid4())
        
        # Initialize services
        pdf_service = PDFService()
        groq_service = GroqService()
        scraper_service = ScraperService()
        
        # Handle PDF upload
        pdf_text = None
        pdf_summary = None
        pdf_metadata = None
        pdf_filename = None
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            pdf_filename = f"{analysis_id}_{filename}"
            pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], pdf_filename)
            file.save(pdf_path)
            
            # Extract text and metadata
            pdf_text = pdf_service.extract_text(pdf_path)
            pdf_metadata = pdf_service.get_pdf_metadata(pdf_path)
            
            # Summarize PDF
            pdf_summary = groq_service.summarize_text(pdf_text)
            
            # Use PDF title or summary to create search topic
            if not topic:
                topic = pdf_metadata.get('title', 'Unknown')
                if topic == 'Unknown' and pdf_summary:
                    topic = pdf_summary[:100]
        
        # Elaborate on topic
        topic_elaboration = groq_service.elaborate_topic(topic)
        
        # Store initial data
        analysis_results[analysis_id] = {
            'id': analysis_id,
            'topic': topic,
            'research_type': research_type,
            'pdf_filename': pdf_filename,
            'pdf_summary': pdf_summary,
            'pdf_metadata': pdf_metadata,
            'topic_elaboration': topic_elaboration,
            'status': 'processing'
        }
        
        return jsonify({
            'status': 'success',
            'analysis_id': analysis_id,
            'redirect': f'/analysis/{analysis_id}'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/analysis/<analysis_id>')
def analysis_page(analysis_id):
    if analysis_id not in analysis_results:
        return "Analysis not found", 404
    
    return render_template('analysis.html', analysis_id=analysis_id)

@app.route('/api/analysis/<analysis_id>/process', methods=['POST'])
def process_analysis(analysis_id):
    try:
        if analysis_id not in analysis_results:
            return jsonify({'error': 'Analysis not found'}), 404
        
        data = analysis_results[analysis_id]
        groq_service = GroqService()
        scraper_service = ScraperService()
        
        # Determine number of sources based on research type
        max_results = 10 if data['research_type'] == 'deep' else 5
        
        # Search multiple sources
        all_sources = []
        
        # Search arXiv
        try:
            arxiv_results = scraper_service.search_arxiv(data['topic'], max_results)
            all_sources.extend(arxiv_results)
            print(f"Found {len(arxiv_results)} arXiv papers")
        except Exception as e:
            print(f"arXiv search failed: {str(e)}")
        
        # Search Semantic Scholar
        try:
            semantic_results = scraper_service.search_semantic_scholar(data['topic'], max_results)
            all_sources.extend(semantic_results)
            print(f"Found {len(semantic_results)} Semantic Scholar papers")
        except Exception as e:
            print(f"Semantic Scholar search failed: {str(e)}")
        
        # Search Google Scholar (may be rate limited)
        try:
            scholar_results = scraper_service.search_google_scholar(data['topic'], max_results // 2)
            all_sources.extend(scholar_results)
            print(f"Found {len(scholar_results)} Google Scholar papers")
        except Exception as e:
            print(f"Google Scholar search failed: {str(e)}")
        
        if not all_sources:
            return jsonify({'error': 'No sources found. Please try a different topic.'}), 400
        
        # Analyze sources
        sources_text = json.dumps(all_sources[:10], indent=2)  # Limit to 10 sources for analysis
        try:
            source_analysis = groq_service.analyze_sources(sources_text)
            print("Source analysis completed")
        except Exception as e:
            print(f"Source analysis failed: {str(e)}")
            source_analysis = "Analysis unavailable"
        
        # Generate final research report
        combined_data = {
            'topic': data['topic'],
            'pdf_summary': data.get('pdf_summary'),
            'topic_elaboration': data.get('topic_elaboration'),
            'sources': all_sources[:10],
            'source_analysis': source_analysis
        }
        
        try:
            research_report = groq_service.generate_research_report(
                json.dumps(combined_data, indent=2),
                data['research_type']
            )
            print("Research report generated")
        except Exception as e:
            print(f"Report generation failed: {str(e)}")
            research_report = f"Error generating report: {str(e)}"
        
        # Update results
        analysis_results[analysis_id].update({
            'sources': all_sources,
            'source_analysis': source_analysis,
            'research_report': research_report,
            'status': 'completed'
        })
        
        return jsonify({
            'status': 'success',
            'data': analysis_results[analysis_id]
        }), 200
        
    except Exception as e:
        print(f"Process analysis error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/analysis/<analysis_id>/status', methods=['GET'])
def get_analysis_status(analysis_id):
    if analysis_id not in analysis_results:
        return jsonify({'error': 'Analysis not found'}), 404
    
    return jsonify(analysis_results[analysis_id]), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
