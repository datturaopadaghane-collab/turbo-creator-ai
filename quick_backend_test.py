#!/usr/bin/env python3
"""
Quick Backend Test for Turbo Creator AI
Focused test of core endpoints with performance measurement
"""

import asyncio
import aiohttp
import json
import time

BACKEND_URL = "https://creator-hub-661.preview.emergentagent.com/api"

async def test_endpoint(session, name, endpoint, data):
    """Test a single endpoint and return detailed results"""
    print(f"\n🧪 Testing: {name}")
    print(f"   Endpoint: {endpoint}")
    
    start_time = time.time()
    
    try:
        async with session.post(
            f"{BACKEND_URL}{endpoint}",
            json=data,
            timeout=aiohttp.ClientTimeout(total=15)
        ) as response:
            
            elapsed = time.time() - start_time
            response_text = await response.text()
            
            print(f"   Status: {response.status}")
            print(f"   Time: {elapsed:.2f}s")
            print(f"   Size: {len(response_text)} chars")
            
            if response.status == 200:
                try:
                    json_data = json.loads(response_text)
                    # Preview content
                    for key, value in json_data.items():
                        if isinstance(value, str) and len(value) > 50:
                            preview = value[:100] + "..." if len(value) > 100 else value
                            print(f"   {key}: {preview}")
                        else:
                            print(f"   {key}: {value}")
                    
                    return {"status": "PASSED", "time": elapsed, "size": len(response_text), "content": json_data}
                except json.JSONDecodeError:
                    print(f"   ❌ Invalid JSON response")
                    return {"status": "JSON_ERROR", "time": elapsed, "content": response_text}
            else:
                print(f"   ❌ HTTP Error: {response_text}")
                return {"status": "HTTP_ERROR", "time": elapsed, "content": response_text}
                
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"   ❌ Request failed: {str(e)}")
        return {"status": "REQUEST_ERROR", "time": elapsed, "error": str(e)}

async def main():
    """Run focused backend tests"""
    print("🎯 TURBO CREATOR AI - QUICK BACKEND TEST")
    print("=" * 60)
    
    async with aiohttp.ClientSession() as session:
        
        # Test each core endpoint
        tests = [
            {
                "name": "Content Ideas Generator",
                "endpoint": "/generate-ideas", 
                "data": {
                    "topic": "workout motivation",
                    "platform": "Instagram",
                    "language": "English",
                    "niche": "Fitness"
                }
            },
            {
                "name": "Script Generator",
                "endpoint": "/generate-script",
                "data": {
                    "idea": "5 minute morning stretch",
                    "platform": "YouTube", 
                    "language": "English",
                    "content_type": "Shorts",
                    "niche": "Fitness"
                }
            },
            {
                "name": "Caption Generator", 
                "endpoint": "/generate-caption",
                "data": {
                    "topic": "chest workout tips",
                    "platform": "Instagram",
                    "language": "English",
                    "niche": "Fitness"
                }
            },
            {
                "name": "Thumbnail Generator",
                "endpoint": "/generate-thumbnail",
                "data": {
                    "video_title": "Get ABS in 30 Days",
                    "platform": "YouTube",
                    "language": "English", 
                    "content_type": "Long Video",
                    "niche": "Fitness"
                }
            },
            {
                "name": "Viral Hooks Generator",
                "endpoint": "/generate-hooks",
                "data": {
                    "platform": "TikTok",
                    "language": "English",
                    "niche": "Comedy"
                }
            },
            {
                "name": "Trending Topics",
                "endpoint": "/trending-topics", 
                "data": {
                    "platform": "YouTube",
                    "language": "English",
                    "content_type": "Shorts", 
                    "niche": "Gaming"
                }
            },
            {
                "name": "Content Planner",
                "endpoint": "/content-planner",
                "data": {
                    "platform": "Instagram",
                    "niche": "Technology",
                    "language": "English"
                }
            },
            {
                "name": "Trending Hashtags",
                "endpoint": "/trending-hashtags",
                "data": {
                    "topic": "AI tools",
                    "platform": "Instagram", 
                    "language": "English",
                    "niche": "Technology"
                }
            }
        ]
        
        results = []
        total_start = time.time()
        
        for test in tests:
            result = await test_endpoint(session, test["name"], test["endpoint"], test["data"])
            results.append(result)
            
        total_time = time.time() - total_start
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 SUMMARY")
        print("=" * 60)
        
        passed = [r for r in results if r["status"] == "PASSED"]
        failed = [r for r in results if r["status"] != "PASSED"] 
        
        print(f"✅ PASSED: {len(passed)}/8")
        print(f"❌ FAILED: {len(failed)}/8")
        print(f"📈 SUCCESS RATE: {len(passed)/8*100:.1f}%")
        print(f"⏱️  TOTAL TIME: {total_time:.2f}s")
        
        if passed:
            times = [r["time"] for r in passed]
            print(f"📊 AVG RESPONSE TIME: {sum(times)/len(times):.2f}s")
            print(f"📏 MAX RESPONSE TIME: {max(times):.2f}s")
        
        # Test Hindi language support
        print(f"\n🌍 Testing Hindi Language Support...")
        hindi_result = await test_endpoint(
            session,
            "Hindi Language Test",
            "/generate-ideas",
            {
                "topic": "fitness tips",
                "platform": "Instagram", 
                "language": "Hindi",
                "niche": "Fitness"
            }
        )
        
        if hindi_result["status"] == "PASSED":
            # Check for Devanagari script
            content_str = str(hindi_result["content"])
            devanagari_chars = sum(1 for char in content_str if '\u0900' <= char <= '\u097F')
            print(f"   Devanagari characters detected: {devanagari_chars}")
        
        # Test Media Analysis (known issue)
        print(f"\n📷 Testing Media Analysis (Expected to fail)...")
        test_image = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
        
        media_result = await test_endpoint(
            session,
            "Media Analysis Test",
            "/analyze-media",
            {
                "image_data": test_image,
                "platform": "Instagram",
                "language": "English",
                "content_type": "Reels", 
                "analysis_type": "ideas"
            }
        )

if __name__ == "__main__":
    asyncio.run(main())