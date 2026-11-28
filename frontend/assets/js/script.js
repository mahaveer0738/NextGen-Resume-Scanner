/* =========================
   MOBILE MENU
========================= */

const menuBtn = document.getElementById("menuBtn");
const navLinks = document.getElementById("navLinks");

menuBtn.addEventListener("click", () => {

    navLinks.classList.toggle("active");

    const icon = menuBtn.querySelector("i");

    if (navLinks.classList.contains("active")) {
        icon.classList.remove("fa-bars");
        icon.classList.add("fa-xmark");
    } else {
        icon.classList.remove("fa-xmark");
        icon.classList.add("fa-bars");
    }

});


/* Close mobile menu after clicking link */

document.querySelectorAll(".nav-links a").forEach(link => {

    link.addEventListener("click", () => {

        navLinks.classList.remove("active");

        const icon = menuBtn.querySelector("i");

        icon.classList.remove("fa-xmark");
        icon.classList.add("fa-bars");

    });

});


/* =========================
   SCROLL FUNCTIONS
========================= */

function scrollToAnalyzer() {

    const target = document.getElementById("hero") || document.getElementById("uploadDropzone");
    if (target) {
        target.scrollIntoView({
            behavior: "smooth"
        });
    }

}


function scrollToTemplates() {

    document.getElementById("templates").scrollIntoView({
        behavior: "smooth"
    });

}


/* =========================
   RESUME FILE UPLOAD
========================= */

const resumeInput = document.getElementById("resumeInput");
const uploadCard = document.getElementById("uploadCard");
const fileName = document.getElementById("fileName");


resumeInput.addEventListener("change", function () {

    if (this.files.length === 0) {
        return;
    }

    const file = this.files[0];

    validateFile(file);

});


function validateFile(file) {

    const maxSize = 5 * 1024 * 1024;

    const allowedTypes = [
        "application/pdf",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    ];

    if (!allowedTypes.includes(file.type)) {
        fileName.innerHTML = "❌ Please upload PDF, DOC or DOCX file.";
        return;
    }

    if (file.size > maxSize) {
        fileName.innerHTML = "❌ File size must be less than 5MB.";
        return;
    }

    // Animated loading experience inside uploadCard
    uploadCard.innerHTML = `
        <div class="loader-spinner-wrapper" style="margin-top: 10px;">
            <div class="ai-pulse-ring"></div>
            <i class="fa-solid fa-wand-magic-sparkles loader-icon"></i>
        </div>
        <h4 style="font-weight: 700; font-size: 18px; margin-bottom: 6px; color: #1e293b;">Analyzing ${file.name}</h4>
        <p id="mainUploadStatus" style="color: #64748b; font-size: 14px; min-height: 22px;">Building RAG embeddings & parsing resume...</p>
        <div class="loader-progress-track" style="margin: 15px auto 10px; max-width: 320px;">
            <div id="mainUploadProgress" class="loader-progress-bar" style="width: 20%;"></div>
        </div>
    `;

    const statusP = document.getElementById("mainUploadStatus");
    const progBar = document.getElementById("mainUploadProgress");
    let pct = 20;

    const interval = setInterval(() => {
        pct = Math.min(pct + 18, 90);
        if (progBar) progBar.style.width = pct + "%";

        if (statusP) {
            if (pct >= 40 && pct < 65) {
                statusP.textContent = "Extracting technical skills & running Groq AI analysis...";
            } else if (pct >= 65 && pct < 85) {
                statusP.textContent = "Generating tailored recommendations with Gemini...";
            } else if (pct >= 85) {
                statusP.textContent = "Finalizing ATS scores & finding live job matches...";
            }
        }
    }, 1000);
    
    // Call the API
    analyzeResume(file)
        .then(data => {
            clearInterval(interval);
            if (progBar) progBar.style.width = "100%";
            if (statusP) statusP.textContent = "Analysis complete! Redirecting...";
            
            // Save results to session storage for the results page
            sessionStorage.setItem('resumeAnalysisResults', JSON.stringify(data));
            // Redirect to results dashboard
            setTimeout(() => {
                window.location.href = 'pages/results.html';
            }, 400);
        })
        .catch(err => {
            clearInterval(interval);
            console.error(err);
            uploadCard.innerHTML = `
                <div style="padding: 20px; text-align: center;">
                    <p style="color: #ef4444; font-weight: 600; margin-bottom: 12px;">❌ Error: ${err.message}</p>
                    <button class="primary-btn small-btn" onclick="location.reload()">Try Again</button>
                </div>
            `;
        });
}


/* =========================
   DRAG & DROP
========================= */

uploadCard.addEventListener("dragover", function (event) {

    event.preventDefault();

    uploadCard.classList.add("dragover");

});


uploadCard.addEventListener("dragleave", function () {

    uploadCard.classList.remove("dragover");

});


uploadCard.addEventListener("drop", function (event) {

    event.preventDefault();

    uploadCard.classList.remove("dragover");

    const files = event.dataTransfer.files;

    if (files.length > 0) {

        const file = files[0];

        resumeInput.files = files;

        validateFile(file);

    }

});




const observer =
    new IntersectionObserver(
        entries => {

            entries.forEach(entry => {

                if (entry.isIntersecting) {

                    entry.target.style.opacity = "1";
                    entry.target.style.transform = "translateY(0)";

                }

            });

        },
        {
            threshold: 0.1
        }
    );


document
    .querySelectorAll(
        ".tool-card, .template-card, .step, .upload-feature"
    )
    .forEach(element => {

        element.style.opacity = "0";

        element.style.transform = "translateY(25px)";

        element.style.transition =
            "opacity 0.6s ease, transform 0.6s ease";

        observer.observe(element);

    });