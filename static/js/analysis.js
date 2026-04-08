document.addEventListener('DOMContentLoaded', async function() {
    const loading = document.getElementById('loading');
    const content = document.getElementById('content');
    
    // Start processing
    try {
        // Trigger analysis processing
        const processResponse = await fetch(`/api/analysis/${analysisId}/process`, {
            method: 'POST'
        });
        
        const result = await processResponse.json();
        
        if (!processResponse.ok) {
            throw new Error(result.error || 'Failed to process analysis');
        }
        const data = result.data;
        
        // Hide loading, show content
        loading.style.display = 'none';
        content.style.display = 'block';
        
        // Display topic
        document.getElementById('topic-title').textContent = data.topic;
        document.getElementById('research-type').textContent = data.research_type.toUpperCase();
        
        // Display PDF info if available
        if (data.pdf_summary) {
            document.getElementById('pdf-info').style.display = 'block';
            
            if (data.pdf_metadata) {
                const meta = data.pdf_metadata;
                document.getElementById('pdf-details').innerHTML = `
                    <p><strong>Title:</strong> ${meta.title}</p>
                    <p><strong>Author:</strong> ${meta.author}</p>
                    <p><strong>Pages:</strong> ${meta.pages}</p>
                `;
            }
            
            document.getElementById('pdf-summary').textContent = data.pdf_summary;
        }
        
        // Display source analysis
        if (data.source_analysis) {
            document.getElementById('analysis').style.display = 'block';
            document.getElementById('analysis-content').innerHTML = marked.parse(data.source_analysis);
        }
        
        // Display sources
        if (data.sources && data.sources.length > 0) {
            document.getElementById('sources').style.display = 'block';
            document.getElementById('source-count').textContent = data.sources.length;
            const sourcesList = document.getElementById('sources-list');
            
            data.sources.forEach((source, index) => {
                const sourceDiv = document.createElement('div');
                sourceDiv.className = 'source-item';
                
                const authors = Array.isArray(source.authors) 
                    ? source.authors.join(', ') 
                    : source.authors || 'Unknown';
                
                sourceDiv.innerHTML = `
                    <h4>${index + 1}. ${source.title}</h4>
                    <div class="meta">
                        <span>${authors}</span> • 
                        <span>${source.year}</span> • 
                        <span>${source.source}</span>
                        ${source.citations ? ` • ${source.citations} citations` : ''}
                    </div>
                    ${source.abstract ? `<div class="abstract">${source.abstract.substring(0, 300)}...</div>` : ''}
                    ${source.url ? `<a href="${source.url}" target="_blank">View Source <i class="fa-solid fa-external-link"></i></a>` : ''}
                `;
                
                sourcesList.appendChild(sourceDiv);
            });
        }
        
        // Display research report with markdown parsing
        if (data.research_report) {
            document.getElementById('report').style.display = 'block';
            document.getElementById('report-content').innerHTML = marked.parse(data.research_report);
        }
        
    } catch (error) {
        console.error('Error:', error);
        loading.innerHTML = `
            <p style="color: #ff6666;">Error processing analysis</p>
            <p style="color: #888888; font-size: 14px; margin-top: 10px;">${error.message}</p>
            <a href="/" style="color: #ffffff; margin-top: 20px; display: inline-block; border: 1px solid #fff; padding: 10px 20px; text-decoration: none;">Go Back</a>
        `;
    }
});
