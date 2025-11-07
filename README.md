# Educator Insights Dashboard 🎓

AI-powered insights from lecture recordings using Tinybird and Google Gemini AI.

## 🎯 Features

- **Real-time Lecture Data**: Fetches lecture recordings from Tinybird database
- **AI-Generated Insights**: Uses Google Gemini AI to analyze teaching performance
- **Educator-Specific Analysis**: View insights for individual educators or all educators
- **Modern UI**: Clean, responsive interface with EduMentor 360 color theme
- **No SQL Required**: Simple architecture using only Tinybird API and Gemini AI

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Tinybird account with lecture data
- Google Gemini API key

### Installation

1. **Clone and navigate to the project**:
   ```bash
   cd /Users/randithasenarathne/educator-insights-dashboard
   ```

2. **Activate virtual environment** (already created):
   ```bash
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   
   The `.env` file is already configured with:
   - `TINYBIRD_API_URL`: Your Tinybird pipe endpoint
   - `TINYBIRD_BEARER_TOKEN`: Your Tinybird authentication token
   - `GEMINI_API_KEY`: Your Google Gemini API key
   - `APP_HOST`: Host to run the server (default: 0.0.0.0)
   - `APP_PORT`: Port to run the server (default: 8000)

5. **Test connections**:
   ```bash
   python test_connection.py
   ```

6. **Run the application**:
   ```bash
   python main.py
   ```

7. **Open your browser**:
   Navigate to `http://localhost:8000`

## 📊 Data Structure

The Tinybird data should have the following fields:
- `user`: Educator email address
- `title`: Lesson/lecture title
- `Transcript`: Full lecture transcript
- `date`: Date of the lecture
- `file`: Audio file URL

## 🎨 Color Theme

The dashboard uses the EduMentor 360 color theme:
- Primary: Teal/Green gradient (#16a085 to #0d7e6e)
- Background: Teal gradient
- Accent colors for insights and highlights

## 🛠️ Architecture

### Simple Two-Service Architecture:

1. **Tinybird Service** (`services/tinybird_service.py`):
   - Fetches lecture recordings from Tinybird API
   - Filters data by educator
   - Extracts unique educator list

2. **Gemini Service** (`services/gemini_service.py`):
   - Analyzes lecture transcripts using Google Gemini AI
   - Generates comprehensive insights
   - Provides both overview and educator-specific analysis
   - Uses async/await for non-blocking API calls

3. **FastAPI Backend** (`main.py`):
   - REST API endpoints for data and insights
   - Serves the web interface
   - Handles educator filtering

4. **Frontend** (`templates/dashboard.html`, `static/`):
   - Clean, responsive UI
   - Real-time insight generation
   - Educator selection dropdown
   - Loading states and error handling

## 📡 API Endpoints

### GET `/`
Main dashboard page

### GET `/api/educators`
Get list of all educators
```json
{
  "success": true,
  "educators": ["educator1@example.com", "educator2@example.com"],
  "count": 2
}
```

### GET `/api/data?educator={email}`
Get lecture data (optionally filtered by educator)
```json
{
  "success": true,
  "data": [...],
  "count": 10,
  "educator": "educator@example.com"
}
```

### GET `/api/insights?educator={email}`
Generate AI insights (all educators or specific educator)
```json
{
  "success": true,
  "insights": {
    "overall_teaching_quality": "...",
    "content_coverage": "...",
    "teaching_patterns": "...",
    "key_insights": ["...", "...", "..."]
  },
  "educator": "educator@example.com",
  "data_count": 10
}
```

### GET `/health`
Health check endpoint
```json
{
  "status": "healthy",
  "service": "Educator Insights Dashboard"
}
```

## 🔧 Key Fixes Applied

1. **Async/Await Fix**: Fixed the Gemini API to work properly with FastAPI's async endpoints
   - Used `asyncio.get_event_loop().run_in_executor()` to run blocking Gemini calls
   - Added proper error handling and logging

2. **Removed SQL Dependencies**: 
   - Removed unnecessary database configuration
   - Simplified configuration to only Tinybird and Gemini
   - Removed unused dependencies from requirements.txt

3. **Field Name Mapping**: 
   - Updated to use correct Tinybird field names (`user`, `title`, `Transcript`)
   - Added fallback field names for flexibility

4. **Color Theme Update**: 
   - Changed from purple gradient to teal/green to match EduMentor 360
   - Updated all UI components with new color scheme

5. **JSON Response Parsing**:
   - Added robust JSON parsing with fallback to text
   - Handles markdown code blocks in Gemini responses
   - Better error messages

## 📝 Usage Examples

### View All Educators Overview
1. Open the dashboard
2. Leave "All Educators (Overview)" selected
3. Click "Generate Insights"
4. View comprehensive analysis across all educators

### View Specific Educator
1. Select an educator from the dropdown
2. Click "Generate Insights" or "Refresh Insights"
3. View personalized analysis for that educator

## 🐛 Troubleshooting

### Server won't start
- Check that port 8000 is available
- Verify virtual environment is activated
- Run `python test_connection.py` to test connections

### Insights loading forever
- Check your Gemini API key is valid
