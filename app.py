from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
import json
import uuid
from services.pdf_service import PDFService
from services.groq_service import GroqService
from services.scraper_service import ScraperService
import time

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
        
        # Update status
        analysis_results[analysis_id]['status'] = 'Fetching from arXiv...'
        
        # Determine number of sources based on research type
        max_results = 10 if data['research_type'] == 'deep' else 3  # Reduced from 5 to 3 for light mode
        
        # Search multiple sources
        all_sources = []
        
        # Search arXiv
        try:
            analysis_results[analysis_id]['status'] = 'Fetching from arXiv...'
            arxiv_results = scraper_service.search_arxiv(data['topic'], max_results)
            all_sources.extend(arxiv_results)
            print(f"Found {len(arxiv_results)} arXiv papers")
        except Exception as e:
            print(f"arXiv search failed: {str(e)}")
        
        # Search Semantic Scholar
        try:
            analysis_results[analysis_id]['status'] = 'Fetching from Semantic Scholar...'
            semantic_results = scraper_service.search_semantic_scholar(data['topic'], max_results)
            all_sources.extend(semantic_results)
            print(f"Found {len(semantic_results)} Semantic Scholar papers")
        except Exception as e:
            print(f"Semantic Scholar search failed: {str(e)}")
        
        # Search Google Scholar
        try:
            analysis_results[analysis_id]['status'] = 'Fetching from Google Scholar...'
            scholar_results = scraper_service.search_google_scholar(data['topic'], max_results // 2)
            all_sources.extend(scholar_results)
            print(f"Found {len(scholar_results)} Google Scholar papers")
        except Exception as e:
            print(f"Google Scholar search failed: {str(e)}")
        
        if not all_sources:
            return jsonify({'error': 'No sources found. Please try a different topic.'}), 400
        
        # Analyze sources
        analysis_results[analysis_id]['status'] = 'Analyzing sources...'
        sources_text = json.dumps(all_sources[:10], indent=2)
        try:
            source_analysis = groq_service.analyze_sources(sources_text)
            print("Source analysis completed")
        except Exception as e:
            print(f"Source analysis failed: {str(e)}")
            source_analysis = "Analysis unavailable"
        
        # Generate graph with AI
        analysis_results[analysis_id]['status'] = 'Generating visualization...'
        graph_data = None
        
        try:
            # Step 1: Ask AI for historical data
            data_prompt = f"""Generate historical data for "{data['topic']}". Return ONLY valid JSON with no explanations.

Format:
{{
    "metric": "specific metric name with units",
    "data": [
        {{"year": 2010, "value": 100}},
        {{"year": 2011, "value": 105}}
    ],
    "source": "Estimated",
    "trend": "increasing or decreasing"
}}

Provide 15-20 realistic data points from 2010-2025."""

            print("Asking AI for historical data...")
            
            response1 = groq_service.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are a data API. Return ONLY valid JSON. No markdown, no explanations, no text before or after JSON."},
                    {"role": "user", "content": data_prompt}
                ],
                model=groq_service.model,
                temperature=0.2,
                max_tokens=1500
            )
            
            response_text = response1.choices[0].message.content.strip()
            
            # Clean response - remove markdown code blocks if present
            if '```' in response_text:
                parts = response_text.split('```')
                for part in parts:
                    if part.strip().startswith('json'):
                        response_text = part[4:].strip()
                        break
                    elif part.strip() and part.strip()[0] == '{':
                        response_text = part.strip()
                        break
            
            # Remove any leading/trailing non-JSON text
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}')
            if start_idx != -1 and end_idx != -1:
                response_text = response_text[start_idx:end_idx+1]
            
            try:
                historical_data = json.loads(response_text)
            except json.JSONDecodeError:
                print(f"Failed to parse JSON. Using fallback data.")
                historical_data = {
                    "metric": f"{data['topic']} Metric",
                    "data": [
                        {"year": 2010, "value": 100},
                        {"year": 2015, "value": 130},
                        {"year": 2020, "value": 175},
                        {"year": 2025, "value": 245}
                    ],
                    "source": "Sample Data",
                    "trend": "increasing"
                }
            
            years = [d['year'] for d in historical_data['data']]
            values = [d['value'] for d in historical_data['data']]
            last_year = max(years)
            
            # Step 2: Ask AI to predict future values
            prediction_prompt = f"""Predict future values based on this trend: {historical_data.get('trend', 'unknown')}
Last value: {values[-1]} in year {last_year}

Return ONLY valid JSON:
{{
    "predictions": [
        {{"year": {last_year + 1}, "value": number}},
        {{"year": {last_year + 2}, "value": number}},
        {{"year": {last_year + 3}, "value": number}},
        {{"year": {last_year + 4}, "value": number}},
        {{"year": {last_year + 5}, "value": number}}
    ],
    "confidence": "low/medium/high",
    "reasoning": "brief explanation"
}}"""

            print("Asking AI for predictions...")
            
            response2 = groq_service.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are a data API. Return ONLY valid JSON. No markdown, no explanations, no text before or after JSON."},
                    {"role": "user", "content": prediction_prompt}
                ],
                model=groq_service.model,
                temperature=0.2,
                max_tokens=800
            )
            
            prediction_text = response2.choices[0].message.content.strip()
            
            # Clean response
            if '```' in prediction_text:
                parts = prediction_text.split('```')
                for part in parts:
                    if part.strip().startswith('json'):
                        prediction_text = part[4:].strip()
                        break
                    elif part.strip() and part.strip()[0] == '{':
                        prediction_text = part.strip()
                        break
            
            start_idx = prediction_text.find('{')
            end_idx = prediction_text.rfind('}')
            if start_idx != -1 and end_idx != -1:
                prediction_text = prediction_text[start_idx:end_idx+1]
            
            try:
                prediction_data = json.loads(prediction_text)
            except json.JSONDecodeError:
                print(f"Failed to parse prediction JSON. Using fallback.")
                last_value = values[-1] if values else 100
                trend_multiplier = 1.05 if historical_data.get('trend') == 'increasing' else 0.95
                prediction_data = {
                    "predictions": [
                        {"year": last_year + 1, "value": round(last_value * trend_multiplier, 2)},
                        {"year": last_year + 2, "value": round(last_value * trend_multiplier ** 2, 2)},
                        {"year": last_year + 3, "value": round(last_value * trend_multiplier ** 3, 2)},
                        {"year": last_year + 4, "value": round(last_value * trend_multiplier ** 4, 2)},
                        {"year": last_year + 5, "value": round(last_value * trend_multiplier ** 5, 2)}
                    ],
                    "confidence": "medium",
                    "reasoning": "Predicted based on historical trend"
                }
            
            # Combine historical and predicted data
            all_years = years + [p['year'] for p in prediction_data['predictions']]
            all_values = values + [p['value'] for p in prediction_data['predictions']]
            prediction_start_index = len(years)
            
            graph_data = {
                'years': all_years,
                'values': all_values,
                'metric': historical_data['metric'],
                'source': historical_data.get('source', 'AI Generated'),
                'trend': historical_data.get('trend', 'unknown'),
                'prediction_start': prediction_start_index,
                'confidence': prediction_data.get('confidence', 'medium'),
                'reasoning': prediction_data.get('reasoning', '')
            }
            
            print(f"Graph generated: {len(all_years)} data points")
                    
        except Exception as e:
            print(f"Graph generation failed: {str(e)}")
            graph_data = None
        
        # Generate final research report
        analysis_results[analysis_id]['status'] = 'Generating literature review...'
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
            'graph_data': graph_data,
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

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        topic = data.get('topic', '')
        context = data.get('context', '')
        
        if not message:
            return jsonify({'error': 'Message is required'}), 400
        
        groq_service = GroqService()
        
        # Create a focused prompt for the chat
        chat_prompt = f"""You are Curio, an AI research assistant. The user is asking about research on: "{topic}"

User question: {message}

Provide a clear, concise, and helpful answer. Use markdown formatting for better readability. Keep your response focused and informative."""

        response = groq_service.client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are Curio, a helpful AI research assistant. Provide clear, concise answers about research topics. Use markdown formatting."},
                {"role": "user", "content": chat_prompt}
            ],
            model=groq_service.model,
            temperature=0.7,
            max_tokens=800
        )
        
        answer = response.choices[0].message.content
        
        return jsonify({
            'status': 'success',
            'response': answer
        }), 200
        
    except Exception as e:
        print(f"Chat error: {str(e)}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
