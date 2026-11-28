// Smooth scroll for nav links and buttons
function scrollToUpload() {
    const heroSection = document.getElementById('hero');
    if (heroSection) {
        heroSection.scrollIntoView({ behavior: 'smooth' });
    }
}

document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({ behavior: 'smooth' });
        }
    });
});

// Drag and drop functionality
const dropzone = document.getElementById('uploadDropzone');
const fileInput = document.getElementById('resumeInput');

if (dropzone) {
    dropzone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropzone.style.borderColor = 'var(--secondary)';
        dropzone.style.backgroundColor = 'var(--bg-alt)';
    });

    dropzone.addEventListener('dragleave', (e) => {
        e.preventDefault();
        dropzone.style.borderColor = 'var(--primary)';
        dropzone.style.backgroundColor = 'var(--bg-card)';
    });

    dropzone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropzone.style.borderColor = 'var(--primary)';
        dropzone.style.backgroundColor = 'var(--bg-card)';
        
        if (e.dataTransfer.files.length) {
            fileInput.files = e.dataTransfer.files;
            handleFileUpload(fileInput);
        }
    });
}

function handleFileUpload(input) {
    const file = input.files[0];
    if (file) {
        // Validate file type
        const validTypes = ['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
        if (!validTypes.includes(file.type) && !file.name.match(/\.(pdf|doc|docx)$/i)) {
            alert('Please upload a PDF or DOCX file.');
            return;
        }

        // Validate file size (max 5MB)
        if (file.size > 5 * 1024 * 1024) {
            alert('File is too large. Max size is 5MB.');
            return;
        }

        document.getElementById('dropzoneContent').style.display = 'none';
        document.getElementById('fileSelectedState').style.display = 'block';
        document.getElementById('uploadedFileName').textContent = file.name;
    }
}

function resetUpload() {
    document.getElementById('resumeInput').value = '';
    document.getElementById('dropzoneContent').style.display = 'block';
    document.getElementById('fileSelectedState').style.display = 'none';
    const scanningState = document.getElementById('scanningState');
    if (scanningState) scanningState.style.display = 'none';
}

let scanInterval = null;

function startAnalysis() {
    const fileInput = document.getElementById('resumeInput');
    
    if (!fileInput.files.length) {
        alert("No file selected.");
        return;
    }
    
    const file = fileInput.files[0];
    
    // Switch to active scanning UI
    document.getElementById('fileSelectedState').style.display = 'none';
    const scanningState = document.getElementById('scanningState');
    if (scanningState) scanningState.style.display = 'block';

    const progressBar = document.getElementById('scanProgressBar');
    const scanTitle = document.getElementById('scanTitle');
    const scanStatus = document.getElementById('scanStatus');
    const step1 = document.getElementById('step1');
    const step2 = document.getElementById('step2');
    const step3 = document.getElementById('step3');
    const step4 = document.getElementById('step4');

    // Simulate multi-agent stage progression
    let elapsed = 0;
    if (scanInterval) clearInterval(scanInterval);

    scanInterval = setInterval(() => {
        elapsed += 0.5;
        if (elapsed <= 2.0) {
            if (progressBar) progressBar.style.width = '25%';
            if (scanStatus) scanStatus.textContent = '📄 Parsing document chunks & creating semantic RAG vector store...';
            if (step1) { step1.className = 'step-pill active'; }
        } else if (elapsed <= 5.0) {
            if (progressBar) progressBar.style.width = '50%';
            if (scanStatus) scanStatus.textContent = '⚡ Groq LPU running structural ATS compatibility checks...';
            if (step1) { step1.className = 'step-pill done'; }
            if (step2) { step2.className = 'step-pill active'; }
        } else if (elapsed <= 9.0) {
            if (progressBar) progressBar.style.width = '75%';
            if (scanStatus) scanStatus.textContent = '🔑 Extracting technical keywords & mapping industry taxonomy...';
            if (step2) { step2.className = 'step-pill done'; }
            if (step3) { step3.className = 'step-pill active'; }
        } else if (elapsed <= 14.0) {
            if (progressBar) progressBar.style.width = '90%';
            if (scanStatus) scanStatus.textContent = '🌐 Searching live remote jobs & live salary market data...';
            if (step3) { step3.className = 'step-pill done'; }
            if (step4) { step4.className = 'step-pill active'; }
        } else {
            if (progressBar) progressBar.style.width = '96%';
            if (scanStatus) scanStatus.textContent = '✨ Synthesizing insights & generating personalized coaching tips...';
        }
    }, 500);

    // Call the actual API (analyzeResume is defined in api.js)
    analyzeResume(file)
        .then(data => {
            if (scanInterval) clearInterval(scanInterval);
            if (progressBar) progressBar.style.width = '100%';
            if (scanTitle) scanTitle.innerHTML = '✅ <span class="gradient-text">Analysis Complete!</span>';
            if (scanStatus) scanStatus.textContent = 'Redirecting to your interactive dashboard...';
            if (step4) { step4.className = 'step-pill done'; }

            // Save results to session storage for the results page
            sessionStorage.setItem('resumeAnalysisResults', JSON.stringify(data));
            
            // Redirect after brief completion animation
            setTimeout(() => {
                window.location.href = 'pages/results.html';
            }, 600);
        })
        .catch(err => {
            if (scanInterval) clearInterval(scanInterval);
            console.error(err);
            alert(`Error: ${err.message}`);
            // Restore file selected state
            if (scanningState) scanningState.style.display = 'none';
            document.getElementById('fileSelectedState').style.display = 'block';
        });
}
