document.addEventListener('DOMContentLoaded', function() {
    const uploadInput = document.getElementById('pdf-upload');
    const uploadLabel = document.querySelector('.upload-label');
    const analyzeBtn = document.querySelector('.analyze-btn');
    const searchInput = document.querySelector('.search-input');
    const toggleTypeBtn = document.getElementById('toggleType');
    const typeLabel = toggleTypeBtn.querySelector('.type-label');
    const typeIcon = toggleTypeBtn.querySelector('i');
    let selectedType = 'light';

    // Handle research type toggle
    toggleTypeBtn.addEventListener('click', function() {
        if (selectedType === 'light') {
            selectedType = 'deep';
            typeLabel.textContent = 'Deep';
            typeIcon.className = 'fa-solid fa-brain';
            toggleTypeBtn.classList.add('deep');
        } else {
            selectedType = 'light';
            typeLabel.textContent = 'Light';
            typeIcon.className = 'fa-solid fa-bolt';
            toggleTypeBtn.classList.remove('deep');
        }
    });

    uploadInput.addEventListener('change', function(e) {
        if (e.target.files.length > 0) {
            const fileName = e.target.files[0].name;
            uploadLabel.querySelector('.upload-text').textContent = fileName;
        }
    });

    analyzeBtn.addEventListener('click', async function() {
        const topic = searchInput.value.trim();
        const file = uploadInput.files[0];

        if (!topic && !file) {
            alert('Please enter a research topic or upload a PDF');
            return;
        }

        // Disable button during request
        analyzeBtn.disabled = true;
        analyzeBtn.textContent = 'ANALYZING...';

        const formData = new FormData();
        if (topic) formData.append('topic', topic);
        if (file) formData.append('pdf', file);
        formData.append('type', selectedType);

        try {
            const response = await fetch('/api/analyze', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (response.ok) {
                console.log('Analysis started:', data);
                // Redirect to analysis page
                window.location.href = data.redirect;
            } else {
                alert('Error: ' + data.error);
            }
        } catch (error) {
            console.error('Error:', error);
            alert('Failed to connect to server');
        } finally {
            analyzeBtn.disabled = false;
            analyzeBtn.textContent = 'ANALYZE';
        }
    });

    searchInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            analyzeBtn.click();
        }
    });
});
