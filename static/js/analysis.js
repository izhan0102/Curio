document.addEventListener('DOMContentLoaded', async function() {
    const loading = document.getElementById('loading');
    const loadingText = document.getElementById('loading-text');
    const content = document.getElementById('content');
    
    // Agent steps animation
    const steps = [
        { id: 'step-1', text: 'Initializing AI agent...', duration: 2000 },
        { id: 'step-2', text: 'Searching research databases...', duration: 3000 },
        { id: 'step-3', text: 'Analyzing paper abstracts...', duration: 4000 },
        { id: 'step-4', text: 'Identifying key themes...', duration: 3000 },
        { id: 'step-5', text: 'Generating insights...', duration: 5000 },
        { id: 'step-6', text: 'Writing literature review...', duration: 8000 }
    ];
    
    let currentStep = 0;
    
    const animateSteps = () => {
        if (currentStep < steps.length) {
            const step = steps[currentStep];
            const stepEl = document.getElementById(step.id);
            
            // Mark previous as completed
            if (currentStep > 0) {
                const prevStep = document.getElementById(steps[currentStep - 1].id);
                prevStep.classList.remove('active');
                prevStep.classList.add('completed');
                prevStep.querySelector('i').className = 'fa-solid fa-check-circle';
            }
            
            // Mark current as active
            stepEl.classList.add('active');
            stepEl.querySelector('i').className = 'fa-solid fa-circle-notch fa-spin';
            loadingText.textContent = step.text;
            
            currentStep++;
            setTimeout(animateSteps, step.duration);
        }
    };
    
    animateSteps();
    
    // Poll for status updates
    const pollStatus = async () => {
        try {
            const statusResponse = await fetch(`/api/analysis/${analysisId}/status`);
            const statusData = await statusResponse.json();
            
            if (statusData.status && statusData.status !== 'completed' && statusData.status !== 'processing') {
                loadingText.textContent = statusData.status;
            }
        } catch (error) {
            console.error('Status poll error:', error);
        }
    };
    
    // Start polling
    const pollInterval = setInterval(pollStatus, 1000);
    
    // Start processing
    try {
        // Trigger analysis processing
        const processResponse = await fetch(`/api/analysis/${analysisId}/process`, {
            method: 'POST'
        });
        
        clearInterval(pollInterval);
        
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
        
        // Store topic for chat
        currentTopic = data.topic;
        currentResearchData = JSON.stringify({
            topic: data.topic,
            hasReport: !!data.research_report,
            hasGraph: !!data.graph_data
        });
        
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
        
        // Display source analysis (Research Clusters, Key Papers, Debates) - FIRST
        if (data.source_analysis) {
            document.getElementById('analysis').style.display = 'block';
            document.getElementById('analysis-content').innerHTML = marked.parse(data.source_analysis);
        }
        
        // Display research report (Literature Review) - SECOND
        if (data.research_report) {
            document.getElementById('report').style.display = 'block';
            document.getElementById('report-content').innerHTML = marked.parse(data.research_report);
        }
        
        // Display graph if available - THIRD (before conclusion/sources)
        if (data.graph_data && data.graph_data.years && data.graph_data.values) {
            document.getElementById('graph-section').style.display = 'block';
            
            const ctx = document.getElementById('researchChart').getContext('2d');
            const graphData = data.graph_data;
            const predictionStart = graphData.prediction_start || graphData.years.length;
            
            // Split into historical and predicted
            const historicalYears = graphData.years.slice(0, predictionStart);
            const historicalValues = graphData.values.slice(0, predictionStart);
            const predictedYears = graphData.years.slice(predictionStart - 1);
            const predictedValues = graphData.values.slice(predictionStart - 1);
            
            // Determine if prediction is going up or down
            const lastHistorical = historicalValues[historicalValues.length - 1];
            const lastPredicted = predictedValues[predictedValues.length - 1];
            const isIncreasing = lastPredicted > lastHistorical;
            
            // Choose color based on trend
            const predictionColor = isIncreasing ? '#4ade80' : '#ff6b6b'; // green if up, red if down
            const predictionBgColor = isIncreasing ? 'rgba(74, 222, 128, 0.1)' : 'rgba(255, 107, 107, 0.1)';
            
            new Chart(ctx, {
                type: 'line',
                data: {
                    labels: graphData.years,
                    datasets: [
                        {
                            label: 'Historical Data',
                            data: historicalValues.concat(Array(predictedYears.length - 1).fill(null)),
                            borderColor: '#ffffff',
                            backgroundColor: 'rgba(255, 255, 255, 0.1)',
                            borderWidth: 3,
                            fill: true,
                            tension: 0.4,
                            pointRadius: 5,
                            pointHoverRadius: 7,
                            pointBackgroundColor: '#ffffff',
                            pointBorderColor: '#000000',
                            pointBorderWidth: 2
                        },
                        {
                            label: 'Predicted Data',
                            data: Array(predictionStart - 1).fill(null).concat(predictedValues),
                            borderColor: predictionColor,
                            backgroundColor: predictionBgColor,
                            borderWidth: 3,
                            borderDash: [10, 5],
                            fill: true,
                            tension: 0.4,
                            pointRadius: 5,
                            pointHoverRadius: 7,
                            pointBackgroundColor: predictionColor,
                            pointBorderColor: '#000000',
                            pointBorderWidth: 2
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: true,
                            labels: {
                                color: '#ffffff',
                                font: { size: 14 }
                            }
                        },
                        tooltip: {
                            backgroundColor: '#1a1a1a',
                            titleColor: '#ffffff',
                            bodyColor: '#cccccc',
                            borderColor: '#333333',
                            borderWidth: 1,
                            padding: 12
                        }
                    },
                    scales: {
                        x: {
                            grid: {
                                color: 'rgba(255, 255, 255, 0.1)',
                                drawBorder: false
                            },
                            ticks: {
                                color: '#cccccc',
                                font: { size: 12 }
                            }
                        },
                        y: {
                            grid: {
                                color: 'rgba(255, 255, 255, 0.1)',
                                drawBorder: false
                            },
                            ticks: {
                                color: '#cccccc',
                                font: { size: 12 }
                            }
                        }
                    }
                }
            });
            
            const metric = graphData.metric || 'Trend';
            const source = graphData.source || 'AI Generated';
            const trend = graphData.trend || 'unknown';
            const confidence = graphData.confidence || 'N/A';
            const reasoning = graphData.reasoning || '';
            
            document.getElementById('graph-caption').innerHTML = `
                <strong>${metric}</strong> | 
                Trend: ${trend} | 
                Prediction Confidence: ${confidence} | 
                Source: ${source}<br>
                <em style="color: #666666; font-size: 12px; margin-top: 5px; display: block;">${reasoning}</em>
            `;
        }
        
        // Display sources AFTER graph - LAST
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
        
        // Show sidebar with smooth transition
        document.querySelector('.sidebar').classList.add('visible');
        document.querySelector('.main-content').classList.add('with-sidebar');
        
        // Unlock chat after analysis is complete
        unlockChat();
        
    } catch (error) {
        clearInterval(pollInterval);
        console.error('Error:', error);
        loading.innerHTML = `
            <p style="color: #ff6666;">Error processing analysis</p>
            <p style="color: #888888; font-size: 14px; margin-top: 10px;">${error.message}</p>
            <a href="/" style="color: #ffffff; margin-top: 20px; display: inline-block; border: 1px solid #fff; padding: 10px 20px; text-decoration: none;">Go Back</a>
        `;
    }
});
