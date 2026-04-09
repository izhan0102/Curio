document.addEventListener('DOMContentLoaded', function() {
    const authModal = document.getElementById('authModal');
    const authForm = document.getElementById('authForm');
    const switchBtn = document.getElementById('switchBtn');
    const authTitle = document.getElementById('authTitle');
    const authSubtitle = document.getElementById('authSubtitle');
    const authSubmitBtn = document.getElementById('authSubmitBtn');
    const switchText = document.getElementById('switchText');
    const nameGroup = document.getElementById('nameGroup');
    
    let isLogin = true;
    
    // Check if user is logged in
    const isLoggedIn = localStorage.getItem('curioLoggedIn');
    if (isLoggedIn) {
        authModal.style.display = 'none';
    }
    
    // Switch between login and signup
    switchBtn.addEventListener('click', function() {
        isLogin = !isLogin;
        
        if (isLogin) {
            authTitle.textContent = 'LOGIN';
            authSubtitle.textContent = 'Access your research workspace';
            authSubmitBtn.textContent = 'LOGIN';
            switchText.textContent = "Don't have an account?";
            switchBtn.textContent = 'SIGN UP';
            nameGroup.style.display = 'none';
        } else {
            authTitle.textContent = 'SIGN UP';
            authSubtitle.textContent = 'Create your research account';
            authSubmitBtn.textContent = 'SIGN UP';
            switchText.textContent = 'Already have an account?';
            switchBtn.textContent = 'LOGIN';
            nameGroup.style.display = 'block';
        }
    });
    
    // Handle auth form submission
    authForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        // Simulate login/signup (accept any credentials)
        localStorage.setItem('curioLoggedIn', 'true');
        authModal.style.display = 'none';
    });
    
    const uploadInput = document.getElementById('pdf-upload');
    const uploadBox = document.querySelector('.upload-box');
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
            typeLabel.textContent = 'DEEP';
            typeIcon.className = 'fa-solid fa-brain';
            toggleTypeBtn.classList.add('deep');
        } else {
            selectedType = 'light';
            typeLabel.textContent = 'LIGHT';
            typeIcon.className = 'fa-solid fa-bolt';
            toggleTypeBtn.classList.remove('deep');
        }
    });

    uploadInput.addEventListener('change', function(e) {
        if (e.target.files.length > 0) {
            const fileName = e.target.files[0].name;
            uploadBox.querySelector('.upload-text').textContent = fileName;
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
        analyzeBtn.querySelector('span').textContent = 'ANALYZING...';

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
                window.location.href = data.redirect;
            } else {
                alert('Error: ' + data.error);
            }
        } catch (error) {
            console.error('Error:', error);
            alert('Failed to connect to server');
        } finally {
            analyzeBtn.disabled = false;
            analyzeBtn.querySelector('span').textContent = 'START ANALYSIS';
        }
    });

    searchInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            analyzeBtn.click();
        }
    });
});
