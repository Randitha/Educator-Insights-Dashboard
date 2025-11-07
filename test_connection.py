#!/usr/bin/env python3
"""
Test script to verify Tinybird and Gemini connectivity
"""
import asyncio
import sys
from config import settings
from services.tinybird_service import tinybird_service
from services.gemini_service import gemini_service


async def test_tinybird():
    """Test Tinybird connection"""
    print("🔄 Testing Tinybird connection...")
    try:
        data = await tinybird_service.fetch_lecture_data()
        print(f"✅ Tinybird connection successful!")
        print(f"   Retrieved {len(data)} lecture records")
        
        if data:
            print(f"   Sample record keys: {list(data[0].keys())}")
            
        educators = await tinybird_service.get_educators()
        print(f"   Found {len(educators)} unique educators")
        if educators:
            print(f"   Educators: {', '.join(educators[:3])}{'...' if len(educators) > 3 else ''}")
        
        return True
    except Exception as e:
        print(f"❌ Tinybird connection failed: {e}")
        return False


async def test_gemini():
    """Test Gemini AI connection"""
    print("\n🔄 Testing Gemini AI connection...")
    try:
        # Fetch sample data
        data = await tinybird_service.fetch_lecture_data()
        
        if not data:
            print("⚠️  No data available to test Gemini")
            return False
            
        # Generate simple overview insights
        print("   Generating test insights...")
        insights = await gemini_service.generate_overview_insights(data[:5])  # Use only 5 records for test
        
        if insights and not insights.get('error'):
            print(f"✅ Gemini AI connection successful!")
            print(f"   Generated insights with {len(insights)} sections")
            return True
        else:
            print(f"❌ Gemini AI failed: {insights.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ Gemini AI connection failed: {e}")
        return False


async def main():
    """Main test function"""
    print("=" * 60)
    print("🧪 Educator Insights Dashboard - Connection Test")
    print("=" * 60)
    
    tinybird_ok = await test_tinybird()
    gemini_ok = await test_gemini()
    
    print("\n" + "=" * 60)
    if tinybird_ok and gemini_ok:
        print("✅ All tests passed! You're ready to run the application.")
        print("\nTo start the server, run:")
        print("   python main.py")
    else:
        print("❌ Some tests failed. Please check your configuration.")
        sys.exit(1)
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
