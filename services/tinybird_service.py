import httpx
from typing import List, Dict, Any, Optional
from config import settings
import logging

logger = logging.getLogger(__name__)


class TinybirdService:
    """Service for interacting with Tinybird API"""
    
    def __init__(self):
        self.api_url = settings.tinybird_api_url
        self.headers = {
            "Authorization": f"Bearer {settings.tinybird_bearer_token}"
        }
    
    async def fetch_lecture_data(self) -> List[Dict[str, Any]]:
        """
        Fetch lecture recordings data from Tinybird
        
        Returns:
            List of lecture recordings with educator email, lesson name, and transcript
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(self.api_url, headers=self.headers)
                response.raise_for_status()
                
                data = response.json()
                
                # Tinybird typically returns data in a 'data' field
                if isinstance(data, dict) and 'data' in data:
                    return data['data']
                elif isinstance(data, list):
                    return data
                else:
                    logger.warning(f"Unexpected data format from Tinybird: {type(data)}")
                    return []
                    
        except httpx.HTTPError as e:
            logger.error(f"HTTP error fetching data from Tinybird: {e}")
            raise
        except Exception as e:
            logger.error(f"Error fetching data from Tinybird: {e}")
            raise
    
    async def get_educators(self) -> List[str]:
        """
        Get list of unique educator emails
        
        Returns:
            List of educator email addresses
        """
        try:
            data = await self.fetch_lecture_data()
            educators = set()
            
            for record in data:
                # Handle different possible field names
                email = record.get('user') or record.get('educator_email') or record.get('email') or record.get('educator')
                if email:
                    educators.add(email)
            
            return sorted(list(educators))
            
        except Exception as e:
            logger.error(f"Error extracting educators: {e}")
            return []
    
    async def get_data_by_educator(self, educator_email: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get lecture data, optionally filtered by educator
        
        Args:
            educator_email: Optional email to filter by specific educator
            
        Returns:
            Filtered list of lecture recordings
        """
        try:
            data = await self.fetch_lecture_data()
            
            if not educator_email:
                return data
            
            # Filter by educator
            filtered_data = []
            for record in data:
                email = record.get('user') or record.get('educator_email') or record.get('email') or record.get('educator')
                if email and email.lower() == educator_email.lower():
                    filtered_data.append(record)
            
            return filtered_data
            
        except Exception as e:
            logger.error(f"Error filtering data by educator: {e}")
            return []


# Create singleton instance
tinybird_service = TinybirdService()
