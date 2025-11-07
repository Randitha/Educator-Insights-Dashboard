import google.generativeai as genai
from typing import List, Dict, Any
from config import settings
import logging
import json
import asyncio
from functools import partial

logger = logging.getLogger(__name__)


class GeminiService:
    """Service for generating insights using Google Gemini AI"""
    
    def __init__(self):
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash')
    
    async def generate_overview_insights(self, lecture_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate overview insights for all educators
        
        Args:
            lecture_data: List of all lecture recordings
            
        Returns:
            Dictionary containing comprehensive insights
        """
        try:
            logger.info(f"Generating overview insights for {len(lecture_data)} lectures")
            
            # Prepare summary of data
            total_lectures = len(lecture_data)
            educators = set()
            lesson_titles = []
            
            for record in lecture_data:
                email = record.get('user') or record.get('educator_email') or record.get('email') or record.get('educator')
                if email:
                    educators.add(email)
                
                title = record.get('title') or record.get('lesson_name') or record.get('lesson')
                if title:
                    lesson_titles.append(title)
            
            # Create sample transcripts (first 500 chars of each for analysis)
            sample_transcripts = []
            for record in lecture_data[:10]:  # Analyze first 10 for overview
                transcript = record.get('Transcript') or record.get('transcript', '')
                if transcript:
                    sample_transcripts.append(transcript[:500])
            
            logger.info(f"Found {len(educators)} unique educators and {len(lesson_titles)} lessons")
            
            prompt = f"""
            Analyze the following educational data and provide comprehensive insights:
            
            **Data Summary:**
            - Total Lectures: {total_lectures}
            - Number of Educators: {len(educators)}
            - Educators: {', '.join(list(educators)[:5])}{'...' if len(educators) > 5 else ''}
            - Sample Lesson Titles: {', '.join(lesson_titles[:10])}{'...' if len(lesson_titles) > 10 else ''}
            
            **Sample Transcript Excerpts:**
            {chr(10).join([f"Excerpt {i+1}: {t}..." for i, t in enumerate(sample_transcripts[:5])])}
            
            Please provide insights in the following JSON format:
            {{
                "overall_teaching_quality": "Brief assessment (2-3 sentences)",
                "content_coverage": "Topics and subjects overview (2-3 sentences)",
                "teaching_patterns": "Common methodologies observed (2-3 sentences)",
                "engagement_indicators": "Signs of student engagement (2-3 sentences)",
                "areas_of_excellence": "What's working well (2-3 sentences)",
                "improvement_opportunities": "Suggestions for enhancement (2-3 sentences)",
                "key_insights": ["Insight 1", "Insight 2", "Insight 3"]
            }}
            
            Provide ONLY the JSON response, no additional text.
            """
            
            logger.info("Sending request to Gemini API")
            
            # Run the blocking Gemini call in a thread pool
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                partial(self.model.generate_content, prompt)
            )
            
            logger.info("Received response from Gemini API")
            
            # Parse JSON response
            try:
                # Clean the response text
                response_text = response.text.strip()
                
                # Remove markdown code blocks if present
                if response_text.startswith('```json'):
                    response_text = response_text[7:]
                if response_text.startswith('```'):
                    response_text = response_text[3:]
                if response_text.endswith('```'):
                    response_text = response_text[:-3]
                
                response_text = response_text.strip()
                
                insights = json.loads(response_text)
                insights['total_lectures'] = total_lectures
                insights['total_educators'] = len(educators)
                
                logger.info("Successfully parsed insights")
                return insights
                
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse JSON response: {e}")
                # Fallback to text response
                return {
                    "summary": response.text,
                    "total_lectures": total_lectures,
                    "total_educators": len(educators),
                    "analysis_type": "overview"
                }
            
        except Exception as e:
            logger.error(f"Error generating overview insights: {e}", exc_info=True)
            return {
                "error": str(e),
                "summary": "Unable to generate insights at this time. Please check your API configuration and try again."
            }
    
    async def generate_educator_insights(
        self, 
        educator_email: str, 
        lecture_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Generate insights for a specific educator
        
        Args:
            educator_email: Email of the educator to analyze
            lecture_data: Lecture recordings for this educator
            
        Returns:
            Dictionary containing educator-specific insights
        """
        try:
            logger.info(f"Generating insights for educator: {educator_email}")
            
            total_lectures = len(lecture_data)
            lesson_titles = []
            transcripts_preview = []
            
            for record in lecture_data:
                title = record.get('title') or record.get('lesson_name') or record.get('lesson')
                if title:
                    lesson_titles.append(title)
                
                transcript = record.get('Transcript') or record.get('transcript', '')
                if transcript:
                    transcripts_preview.append(transcript[:800])
            
            logger.info(f"Analyzing {total_lectures} lectures for {educator_email}")
            
            prompt = f"""
            Analyze the teaching performance for educator: {educator_email}
            
            **Educator Data:**
            - Total Lectures: {total_lectures}
            - Lesson Titles: {', '.join(lesson_titles)}
            
            **Transcript Samples:**
            {chr(10).join([f"Lesson {i+1} ({lesson_titles[i] if i < len(lesson_titles) else 'Unknown'}): {t}..." 
                          for i, t in enumerate(transcripts_preview[:5])])}
            
            Please provide insights in the following JSON format:
            {{
                "teaching_style": "Unique characteristics (2-3 sentences)",
                "content_strengths": "Areas of excellence (2-3 sentences)",
                "communication_clarity": "How clearly they explain (2-3 sentences)",
                "student_engagement": "Evidence of engagement (2-3 sentences)",
                "lesson_structure": "Organization assessment (2-3 sentences)",
                "subject_expertise": "Depth of knowledge (2-3 sentences)",
                "personalized_recommendations": ["Recommendation 1", "Recommendation 2", "Recommendation 3"],
                "notable_achievements": "Teaching highlights (2-3 sentences)",
                "growth_areas": "Constructive feedback (2-3 sentences)"
            }}
            
            Provide ONLY the JSON response, no additional text.
            """
            
            logger.info("Sending request to Gemini API for educator-specific insights")
            
            # Run the blocking Gemini call in a thread pool
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                partial(self.model.generate_content, prompt)
            )
            
            logger.info("Received response from Gemini API")
            
            # Parse JSON response
            try:
                # Clean the response text
                response_text = response.text.strip()
                
                # Remove markdown code blocks if present
                if response_text.startswith('```json'):
                    response_text = response_text[7:]
                if response_text.startswith('```'):
                    response_text = response_text[3:]
                if response_text.endswith('```'):
                    response_text = response_text[:-3]
                
                response_text = response_text.strip()
                
                insights = json.loads(response_text)
                insights['educator_email'] = educator_email
                insights['total_lectures'] = total_lectures
                
                logger.info("Successfully parsed educator insights")
                return insights
                
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse JSON response: {e}")
                # Fallback to text response
                return {
                    "summary": response.text,
                    "educator_email": educator_email,
                    "total_lectures": total_lectures,
                    "analysis_type": "educator_specific"
                }
            
        except Exception as e:
            logger.error(f"Error generating educator insights: {e}", exc_info=True)
            return {
                "error": str(e),
                "educator_email": educator_email,
                "summary": f"Unable to generate insights for {educator_email} at this time. Please check your API configuration and try again."
            }


# Create singleton instance
gemini_service = GeminiService()
