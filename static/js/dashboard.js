// Global state
let currentEducator = '';

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    loadEducators();
    
    // Setup event listeners
    document.getElementById('educator-select').addEventListener('change', function(e) {
        currentEducator = e.target.value;
    });
    
    document.getElementById('refresh-btn').addEventListener('click', function() {
        loadInsights();
    });
});

/**
 * Load list of educators into dropdown
 */
async function loadEducators() {
    try {
        const response = await fetch('/api/educators');
        const data = await response.json();
        
        if (data.success && data.educators.length > 0) {
            const select = document.getElementById('educator-select');
            
            // Clear existing options except the first one
            while (select.options.length > 1) {
                select.remove(1);
            }
            
            // Add educators to dropdown
            data.educators.forEach(educator => {
                const option = document.createElement('option');
                option.value = educator;
                option.textContent = educator;
                select.appendChild(option);
            });
        }
    } catch (error) {
        console.error('Error loading educators:', error);
        showError('Failed to load educators list');
    }
}

/**
 * Load and display insights
 */
async function loadInsights() {
    const educator = currentEducator;
    
    // Show loading, hide other sections
    showLoading(true);
    hideError();
    hideStats();
    
    try {
        // Build API URL
        let url = '/api/insights';
        if (educator) {
            url += `?educator=${encodeURIComponent(educator)}`;
        }
        
        // Fetch insights
        const response = await fetch(url);
        const data = await response.json();
        
        showLoading(false);
        
        if (data.success) {
            displayInsights(data.insights, educator);
            updateStats(data);
        } else {
            showError(data.error || 'Failed to generate insights');
        }
        
    } catch (error) {
        console.error('Error loading insights:', error);
        showLoading(false);
        showError('An error occurred while loading insights. Please try again.');
    }
}

/**
 * Display insights in the UI
 */
function displayInsights(insights, educator) {
    const container = document.getElementById('insights-container');
    
    let html = '<div class="insights-content">';
    
    // Add title
    if (educator) {
        html += `<h2 style="margin-bottom: 24px; color: #667eea;">📊 Insights for ${educator}</h2>`;
    } else {
        html += '<h2 style="margin-bottom: 24px; color: #667eea;">📊 Overview Insights - All Educators</h2>';
    }
    
    // If insights has a summary field, display it
    if (insights.summary) {
        html += `<div class="insight-section">
            <h3>📋 Summary</h3>
            <p>${formatText(insights.summary)}</p>
        </div>`;
    }
    
    // Display all other fields as sections
    for (const [key, value] of Object.entries(insights)) {
        if (key === 'summary' || key === 'error' || key === 'educator_email' || 
            key === 'total_lectures' || key === 'total_educators' || key === 'analysis_type') {
            continue;
        }
        
        const sectionTitle = formatSectionTitle(key);
        const icon = getSectionIcon(key);
        
        html += `<div class="insight-section">
            <h3>${icon} ${sectionTitle}</h3>`;
        
        if (typeof value === 'string') {
            html += `<p>${formatText(value)}</p>`;
        } else if (Array.isArray(value)) {
            html += '<ul>';
            value.forEach(item => {
                html += `<li>${formatText(item)}</li>`;
            });
            html += '</ul>';
        } else if (typeof value === 'object') {
            html += '<ul>';
            for (const [subKey, subValue] of Object.entries(value)) {
                html += `<li><strong>${formatSectionTitle(subKey)}:</strong> ${formatText(subValue)}</li>`;
            }
            html += '</ul>';
        }
        
        html += '</div>';
    }
    
    html += '</div>';
    container.innerHTML = html;
}

/**
 * Update statistics display
 */
function updateStats(data) {
    if (data.data_count !== undefined) {
        document.getElementById('total-lectures').textContent = data.data_count;
        document.getElementById('stats-summary').style.display = 'grid';
    }
    
    // Try to extract educator count from insights
    if (data.insights && data.insights.total_educators !== undefined) {
        document.getElementById('total-educators').textContent = data.insights.total_educators;
    } else if (data.educator) {
        document.getElementById('total-educators').textContent = '1';
    }
}

/**
 * Show/hide loading indicator
 */
function showLoading(show) {
    document.getElementById('loading').style.display = show ? 'block' : 'none';
    
    if (show) {
        document.getElementById('insights-container').style.display = 'none';
    } else {
        document.getElementById('insights-container').style.display = 'block';
    }
}

/**
 * Show error message
 */
function showError(message) {
    const errorContainer = document.getElementById('error-container');
    const errorMessage = document.getElementById('error-message');
    
    errorMessage.textContent = message;
    errorContainer.style.display = 'block';
    document.getElementById('insights-container').style.display = 'none';
}

/**
 * Hide error message
 */

function hideError() {
    document.getElementById('error-container').style.display = 'none';
}

/**
 * Hide stats section
 */
function hideStats() {
    document.getElementById('stats-summary').style.display = 'none';
}

/**
 * Format section title from camelCase or snake_case to Title Case
 */
function formatSectionTitle(str) {
    return str
        .replace(/_/g, ' ')
        .replace(/([A-Z])/g, ' $1')
        .replace(/^./, s => s.toUpperCase())
        .trim();
}

/**
 * Format text with basic markdown-like formatting
 */
function formatText(text) {
    if (!text) return '';
    
    // Convert string to string if it's not already
    text = String(text);
    
    // Convert newlines to <br>
    text = text.replace(/\n/g, '<br>');
    
    // Bold text
    text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    
    return text;
}

/**
 * Get icon for section based on title
 */
function getSectionIcon(title) {
    const icons = {
        'teaching_style': '🎭',
        'content_strengths': '💪',
        'communication_clarity': '💬',
        'student_engagement': '👥',
        'lesson_structure': '📋',
        'subject_expertise': '🎓',
        'recommendations': '💡',
        'personalized_recommendations': '💡',
        'notable_achievements': '🏆',
        'growth_areas': '📈',
        'overall_teaching_quality': '⭐',
        'content_coverage': '📚',
        'teaching_patterns': '🔍',
        'engagement_indicators': '📊',
        'areas_of_excellence': '✨',
        'improvement_opportunities': '🎯',
        'key_insights': '💎'
    };
    
    return icons[title] || '📌';
}
