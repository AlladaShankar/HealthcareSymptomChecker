// API configuration - will work with the backend
const API_BASE_URL = '/api';

// DOM elements
const symptomForm = document.getElementById('symptomForm');
const formSection = document.getElementById('formSection');
const resultsSection = document.getElementById('resultsSection');
const emergencyAlert = document.getElementById('emergencyAlert');
const analyzeBtn = document.getElementById('analyzeBtn');
const btnText = analyzeBtn.querySelector('.btn-text');
const loadingSpinner = analyzeBtn.querySelector('.loading-spinner');

// Form submission handler
symptomForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    await analyzeSymptoms();
});

async function analyzeSymptoms() {
    const formData = new FormData(symptomForm);
    const symptoms = formData.get('symptoms').trim();

    if (!symptoms || symptoms.length < 5) {
        alert('Please provide a detailed description of your symptoms.');
        return;
    }

    setLoadingState(true);
    hideEmergencyAlert();

    try {
        const requestData = {
            symptoms: symptoms,
            age_range: formData.get('ageRange') || null,
            duration: formData.get('duration') || null
        };

        const response = await fetch(`${API_BASE_URL}/analyze-symptoms`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestData)
        });

        if (!response.ok) {
            let errorMsg = `HTTP error! status: ${response.status}`;
            try {
                const errorJson = await response.json();
                if (errorJson.detail) {
                    errorMsg = errorJson.detail;
                }
            } catch (e) {}
            showError(errorMsg);
            return;
        }

        const result = await response.json();
        displayResults(result);

        if (result.emergency_detected) {
            showEmergencyAlert();
        }

    } catch (error) {
        console.error('Error analyzing symptoms:', error);
        showError('Unable to analyze symptoms. Please try again.');
    } finally {
        setLoadingState(false);
    }
}

function displayResults(result) {
    const resultsContent = document.getElementById('resultsContent');

    let html = `
        <div class="analysis-summary">
            <div class="urgency-indicator urgency-${result.urgency_level}">
                <strong>Urgency Level: ${result.urgency_level.toUpperCase()}</strong>
            </div>
        </div>

        <div class="conditions-section">
            <h3>Possible Conditions</h3>
    `;

    result.conditions.forEach(condition => {
        html += `
            <div class="condition-item urgency-${condition.severity || 'moderate'}">
                <div class="condition-name">${condition.name}</div>
                <div class="condition-description">${condition.description}</div>
                <div class="confidence-score">Confidence: ${Math.round((condition.confidence || 0.5) * 100)}%</div>
            </div>
        `;
    });

    html += `
        </div>

        <div class="recommendations">
            <h3>Recommended Next Steps</h3>
            <ul>
    `;

    result.recommendations.forEach(rec => {
        html += `<li>${rec}</li>`;
    });

    html += `
            </ul>
        </div>

        <div class="reasoning-section" style="margin-top: 20px; padding: 15px; background: #f8f9fa; border-radius: 8px;">
            <h4>Analysis Reasoning</h4>
            <p style="color: #666; font-size: 0.9rem;">${result.reasoning}</p>
        </div>

        <div class="disclaimer-results" style="margin-top: 20px; padding: 15px; background: #fff3cd; border-radius: 8px;">
            <p><strong>Disclaimer:</strong> ${result.disclaimer}</p>
        </div>
    `;

    resultsContent.innerHTML = html;

    formSection.classList.add('hidden');
    resultsSection.classList.remove('hidden');
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

function showEmergencyAlert() {
    emergencyAlert.classList.remove('hidden');
    emergencyAlert.scrollIntoView({ behavior: 'smooth' });
}

function hideEmergencyAlert() {
    emergencyAlert.classList.add('hidden');
}

function setLoadingState(loading) {
    if (loading) {
        analyzeBtn.disabled = true;
        btnText.classList.add('hidden');
        loadingSpinner.classList.remove('hidden');
    } else {
        analyzeBtn.disabled = false;
        btnText.classList.remove('hidden');
        loadingSpinner.classList.add('hidden');
    }
}

function startNewAnalysis() {
    formSection.classList.remove('hidden');
    resultsSection.classList.add('hidden');
    hideEmergencyAlert();
    symptomForm.reset();
    formSection.scrollIntoView({ behavior: 'smooth' });
}

function showError(message) {
    alert(`Error: ${message}`);
}

// Form reset handler
symptomForm.addEventListener('reset', () => {
    hideEmergencyAlert();
});

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    console.log('Healthcare Symptom Checker initialized');
});
