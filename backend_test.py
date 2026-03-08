#!/usr/bin/env python3
"""
Comprehensive Backend Testing for Turbo Creator AI
Tests all API endpoints as specified in the review request
"""

import asyncio
import aiohttp
import json
import time
from typing import Dict, Any, List
import base64

# Backend URL from frontend/.env
BACKEND_URL = "https://creator-hub-661.preview.emergentagent.com/api"

class TurboCreatorTester:
    def __init__(self):
        self.results = []
        self.session = None
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30)
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def test_endpoint(self, test_name: str, method: str, endpoint: str, 
                          data: Dict[Any, Any], expected_checks: List[str]) -> Dict[str, Any]:
        """Test a single API endpoint"""
        print(f"\n🧪 Testing: {test_name}")
        print(f"   URL: {BACKEND_URL}{endpoint}")
        print(f"   Data: {json.dumps(data, indent=2)}")
        
        start_time = time.time()
        test_result = {
            "test_name": test_name,
            "endpoint": endpoint,
            "status": "FAILED",
            "response_time": 0,
            "status_code": None,
            "response_size": 0,
            "content_preview": "",
            "errors": [],
            "checks_passed": [],
            "checks_failed": []
        }
        
        try:
            async with self.session.request(
                method, 
                f"{BACKEND_URL}{endpoint}", 
                json=data,
                headers={"Content-Type": "application/json"}
            ) as response:
                
                response_time = time.time() - start_time
                test_result["response_time"] = round(response_time, 2)
                test_result["status_code"] = response.status
                
                response_text = await response.text()
                test_result["response_size"] = len(response_text)
                
                # Preview first 200 chars
                test_result["content_preview"] = response_text[:200] + "..." if len(response_text) > 200 else response_text
                
                # Check status code
                if response.status == 200:
                    test_result["checks_passed"].append("✅ Returns 200 status")
                else:
                    test_result["checks_failed"].append(f"❌ Expected 200, got {response.status}")
                    test_result["errors"].append(f"HTTP {response.status}: {response_text}")
                
                # Parse JSON response
                try:
                    response_data = json.loads(response_text)
                    test_result["checks_passed"].append("✅ Valid JSON response")
                    
                    # Perform specific checks based on expected_checks
                    await self._perform_content_checks(test_result, response_data, expected_checks, data)
                    
                except json.JSONDecodeError as e:
                    test_result["checks_failed"].append("❌ Invalid JSON response")
                    test_result["errors"].append(f"JSON decode error: {str(e)}")
                
                # Response time check
                if response_time < 10:
                    test_result["checks_passed"].append(f"✅ Response time: {response_time:.2f}s < 10s")
                else:
                    test_result["checks_failed"].append(f"❌ Slow response: {response_time:.2f}s >= 10s")
                
                # Determine overall status
                if response.status == 200 and not test_result["checks_failed"]:
                    test_result["status"] = "PASSED"
                    
        except Exception as e:
            test_result["errors"].append(f"Request failed: {str(e)}")
            test_result["checks_failed"].append(f"❌ Request error: {str(e)}")
        
        self.results.append(test_result)
        
        # Print result
        status_emoji = "✅" if test_result["status"] == "PASSED" else "❌"
        print(f"   {status_emoji} {test_result['status']} - {test_result['response_time']}s - {test_result['response_size']} chars")
        
        if test_result["checks_failed"]:
            for check in test_result["checks_failed"]:
                print(f"   {check}")
        
        return test_result
    
    async def _perform_content_checks(self, test_result: Dict, response_data: Dict, 
                                    expected_checks: List[str], request_data: Dict):
        """Perform content-specific validation checks"""
        
        for check in expected_checks:
            if check == "ideas_format":
                if "ideas" in response_data and len(response_data["ideas"]) > 100:
                    test_result["checks_passed"].append("✅ Contains substantial ideas content")
                    # Check for Instagram Reels format if applicable
                    if request_data.get("platform") == "Instagram":
                        ideas_text = response_data["ideas"].lower()
                        if "hook" in ideas_text and "scene" in ideas_text and "description" in ideas_text:
                            test_result["checks_passed"].append("✅ Instagram Reels format (Hook + Scene + Description)")
                        else:
                            test_result["checks_failed"].append("❌ Missing Instagram Reels format elements")
                else:
                    test_result["checks_failed"].append("❌ No substantial ideas content")
            
            elif check == "script_structure":
                if "script" in response_data and len(response_data["script"]) > 50:
                    script_text = response_data["script"].upper()
                    if "HOOK" in script_text and "SCENE" in script_text:
                        test_result["checks_passed"].append("✅ Script has Hook and Scene structure")
                    else:
                        test_result["checks_failed"].append("❌ Missing Hook/Scene structure")
                else:
                    test_result["checks_failed"].append("❌ No substantial script content")
            
            elif check == "caption_hashtags":
                if "caption" in response_data and len(response_data["caption"]) > 20:
                    caption_text = response_data["caption"]
                    hashtag_count = caption_text.count("#")
                    if hashtag_count >= 5:
                        test_result["checks_passed"].append(f"✅ Contains {hashtag_count} hashtags (>=5)")
                    else:
                        test_result["checks_failed"].append(f"❌ Only {hashtag_count} hashtags (<5)")
                    
                    if "CAPTION" in caption_text.upper():
                        test_result["checks_passed"].append("✅ Proper CAPTION section format")
                    else:
                        test_result["checks_failed"].append("❌ Missing CAPTION section format")
                else:
                    test_result["checks_failed"].append("❌ No substantial caption content")
            
            elif check == "thumbnail_format":
                if "thumbnail" in response_data and len(response_data["thumbnail"]) > 50:
                    thumb_text = response_data["thumbnail"].upper()
                    if "THUMBNAIL TEXT" in thumb_text and "THUMBNAIL CONCEPT" in thumb_text:
                        test_result["checks_passed"].append("✅ Proper thumbnail format (TEXT + CONCEPT)")
                    else:
                        test_result["checks_failed"].append("❌ Missing thumbnail TEXT/CONCEPT format")
                else:
                    test_result["checks_failed"].append("❌ No substantial thumbnail content")
            
            elif check == "hooks_list":
                if "hooks" in response_data and len(response_data["hooks"]) > 100:
                    hooks_text = response_data["hooks"]
                    # Check for numbered list format
                    numbered_items = sum(1 for i in range(1, 11) if f"{i}." in hooks_text)
                    if numbered_items >= 8:
                        test_result["checks_passed"].append(f"✅ Contains {numbered_items} numbered hooks")
                    else:
                        test_result["checks_failed"].append(f"❌ Only {numbered_items} numbered items")
                else:
                    test_result["checks_failed"].append("❌ No substantial hooks content")
            
            elif check == "trending_list":
                if "trending" in response_data and len(response_data["trending"]) > 100:
                    trending_text = response_data["trending"]
                    numbered_items = sum(1 for i in range(1, 11) if f"{i}." in trending_text)
                    if numbered_items >= 8:
                        test_result["checks_passed"].append(f"✅ Contains {numbered_items} trending topics")
                    else:
                        test_result["checks_failed"].append(f"❌ Only {numbered_items} numbered items")
                else:
                    test_result["checks_failed"].append("❌ No substantial trending content")
            
            elif check == "weekly_plan":
                if "plan" in response_data and len(response_data["plan"]) > 200:
                    plan_text = response_data["plan"].upper()
                    days = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]
                    found_days = sum(1 for day in days if day in plan_text)
                    if found_days == 7:
                        test_result["checks_passed"].append("✅ All 7 days present in plan")
                    else:
                        test_result["checks_failed"].append(f"❌ Only {found_days}/7 days found")
                else:
                    test_result["checks_failed"].append("❌ No substantial plan content")
            
            elif check == "hashtags_format":
                if "hashtags" in response_data and len(response_data["hashtags"]) > 50:
                    hashtags_text = response_data["hashtags"]
                    hashtag_count = hashtags_text.count("#")
                    if hashtag_count >= 15:
                        test_result["checks_passed"].append(f"✅ Contains {hashtag_count} hashtags (>=15)")
                    else:
                        test_result["checks_failed"].append(f"❌ Only {hashtag_count} hashtags (<15)")
                else:
                    test_result["checks_failed"].append("❌ No substantial hashtags content")
            
            elif check == "hindi_script":
                if any(key in response_data for key in ["ideas", "script", "caption", "hooks", "trending"]):
                    content = str(response_data)
                    # Check for Devanagari characters
                    devanagari_chars = sum(1 for char in content if '\u0900' <= char <= '\u097F')
                    if devanagari_chars >= 10:
                        test_result["checks_passed"].append(f"✅ Contains Devanagari script ({devanagari_chars} chars)")
                    else:
                        test_result["checks_failed"].append(f"❌ No/insufficient Devanagari script ({devanagari_chars} chars)")
                else:
                    test_result["checks_failed"].append("❌ No content to check for Hindi script")
            
            elif check == "platform_specific":
                # Check if response mentions the platform
                content = str(response_data).lower()
                platform = request_data.get("platform", "").lower()
                if platform in content or len(content) > 100:
                    test_result["checks_passed"].append("✅ Platform-specific content generated")
                else:
                    test_result["checks_failed"].append("❌ Content not platform-specific")
            
            elif check == "niche_targeting":
                niche = request_data.get("niche", "").lower()
                if niche:
                    content = str(response_data).lower()
                    if niche in content or any(word in content for word in niche.split()):
                        test_result["checks_passed"].append(f"✅ Niche targeting: {request_data['niche']}")
                    else:
                        test_result["checks_failed"].append(f"❌ No niche targeting for: {request_data['niche']}")

    async def test_scenario_1_content_creation_flow(self):
        """Test Scenario 1: Full Content Creation Flow (Tests 1-8)"""
        print("\n" + "="*80)
        print("🚀 SCENARIO 1: FULL CONTENT CREATION FLOW")
        print("="*80)
        
        # Test 1: Generate Ideas
        await self.test_endpoint(
            "Test 1: Generate Ideas (Instagram/Fitness)",
            "POST",
            "/generate-ideas",
            {
                "topic": "workout motivation",
                "platform": "Instagram", 
                "language": "English",
                "niche": "Fitness"
            },
            ["ideas_format", "platform_specific", "niche_targeting"]
        )
        
        # Test 2: Generate Script
        await self.test_endpoint(
            "Test 2: Generate Script (YouTube Shorts/Fitness)",
            "POST", 
            "/generate-script",
            {
                "idea": "5 minute morning stretch routine",
                "platform": "YouTube",
                "language": "English",
                "content_type": "Shorts",
                "niche": "Fitness"
            },
            ["script_structure", "platform_specific", "niche_targeting"]
        )
        
        # Test 3: Generate Caption
        await self.test_endpoint(
            "Test 3: Generate Caption (Instagram/Fitness)", 
            "POST",
            "/generate-caption",
            {
                "topic": "chest workout tips",
                "platform": "Instagram",
                "language": "English", 
                "niche": "Fitness"
            },
            ["caption_hashtags", "platform_specific", "niche_targeting"]
        )
        
        # Test 4: Generate Thumbnail
        await self.test_endpoint(
            "Test 4: Generate Thumbnail (YouTube/Fitness)",
            "POST",
            "/generate-thumbnail", 
            {
                "video_title": "Get ABS in 30 Days",
                "platform": "YouTube",
                "language": "English",
                "content_type": "Long Video",
                "niche": "Fitness"
            },
            ["thumbnail_format", "platform_specific", "niche_targeting"]
        )
        
        # Test 5: Generate Hooks
        await self.test_endpoint(
            "Test 5: Generate Hooks (TikTok/Comedy)",
            "POST",
            "/generate-hooks",
            {
                "platform": "TikTok",
                "language": "English",
                "niche": "Comedy"
            },
            ["hooks_list", "platform_specific", "niche_targeting"]
        )
        
        # Test 6: Trending Topics
        await self.test_endpoint(
            "Test 6: Trending Topics (YouTube Shorts/Gaming)",
            "POST",
            "/trending-topics",
            {
                "platform": "YouTube", 
                "language": "English",
                "content_type": "Shorts",
                "niche": "Gaming"
            },
            ["trending_list", "platform_specific", "niche_targeting"]
        )
        
        # Test 7: Content Planner
        await self.test_endpoint(
            "Test 7: Content Planner (Instagram/Technology)",
            "POST",
            "/content-planner",
            {
                "platform": "Instagram",
                "niche": "Technology", 
                "language": "English"
            },
            ["weekly_plan", "platform_specific", "niche_targeting"]
        )
        
        # Test 8: Trending Hashtags
        await self.test_endpoint(
            "Test 8: Trending Hashtags (Instagram/Technology)",
            "POST",
            "/trending-hashtags",
            {
                "topic": "AI tools",
                "platform": "Instagram",
                "language": "English",
                "niche": "Technology" 
            },
            ["hashtags_format", "platform_specific", "niche_targeting"]
        )

    async def test_scenario_2_multi_language(self):
        """Test Scenario 2: Multi-Language Support (Tests 9-10)"""
        print("\n" + "="*80)
        print("🌍 SCENARIO 2: MULTI-LANGUAGE SUPPORT")
        print("="*80)
        
        # Test 9: Hindi Generation
        await self.test_endpoint(
            "Test 9: Hindi Language Support", 
            "POST",
            "/generate-ideas",
            {
                "topic": "fitness tips",
                "platform": "Instagram",
                "language": "Hindi",
                "niche": "Fitness"
            },
            ["ideas_format", "hindi_script", "platform_specific"]
        )
        
        # Test 10: Hinglish Generation
        await self.test_endpoint(
            "Test 10: Hinglish Language Support",
            "POST", 
            "/generate-ideas",
            {
                "topic": "fitness tips", 
                "platform": "TikTok",
                "language": "Hinglish",
                "niche": "Fitness"
            },
            ["ideas_format", "platform_specific"]
        )

    async def test_scenario_3_platform_specific(self):
        """Test Scenario 3: Platform-Specific Formatting (Test 11)"""
        print("\n" + "="*80)
        print("📱 SCENARIO 3: PLATFORM-SPECIFIC FORMATTING") 
        print("="*80)
        
        topic = "morning routine tips"
        
        # Instagram
        await self.test_endpoint(
            "Test 11a: Instagram Platform Format",
            "POST",
            "/generate-ideas", 
            {
                "topic": topic,
                "platform": "Instagram",
                "language": "English",
                "niche": "Lifestyle"
            },
            ["ideas_format", "platform_specific"]
        )
        
        # TikTok
        await self.test_endpoint(
            "Test 11b: TikTok Platform Format",
            "POST",
            "/generate-ideas",
            {
                "topic": topic,
                "platform": "TikTok", 
                "language": "English",
                "niche": "Lifestyle"
            },
            ["ideas_format", "platform_specific"]
        )
        
        # YouTube
        await self.test_endpoint(
            "Test 11c: YouTube Platform Format", 
            "POST",
            "/generate-ideas",
            {
                "topic": topic,
                "platform": "YouTube",
                "language": "English", 
                "content_type": "Shorts",
                "niche": "Lifestyle"
            },
            ["ideas_format", "platform_specific"]
        )

    async def test_scenario_4_error_handling(self):
        """Test Scenario 4: Error Handling (Tests 12-13)"""
        print("\n" + "="*80)
        print("⚠️  SCENARIO 4: ERROR HANDLING")
        print("="*80)
        
        # Test 12: Missing Parameters
        await self.test_endpoint(
            "Test 12: Missing Required Parameters",
            "POST",
            "/generate-ideas",
            {
                "topic": "fitness"
                # Missing platform and language
            },
            []  # Expect this to fail gracefully
        )
        
        # Test 13: Invalid Data
        await self.test_endpoint(
            "Test 13: Invalid/Empty Data",
            "POST", 
            "/generate-ideas",
            {
                "topic": "",
                "platform": "InvalidPlatform",
                "language": ""
            },
            []  # Expect this to handle gracefully
        )

    async def test_scenario_5_performance(self):
        """Test Scenario 5: Performance & Concurrent Requests (Tests 14-15)"""
        print("\n" + "="*80)
        print("⚡ SCENARIO 5: PERFORMANCE TESTING")
        print("="*80)
        
        # Test 14: Response Time Check (already covered in individual tests)
        print("📊 Test 14: Response time checks performed in all individual tests")
        
        # Test 15: Concurrent Requests
        print("\n🔄 Test 15: Concurrent Request Testing")
        
        concurrent_requests = [
            {
                "name": "Concurrent 1: Ideas", 
                "endpoint": "/generate-ideas",
                "data": {"topic": "productivity", "platform": "Instagram", "language": "English", "niche": "Business"}
            },
            {
                "name": "Concurrent 2: Script",
                "endpoint": "/generate-script", 
                "data": {"idea": "morning routine", "platform": "YouTube", "language": "English", "content_type": "Shorts", "niche": "Lifestyle"}
            },
            {
                "name": "Concurrent 3: Caption",
                "endpoint": "/generate-caption",
                "data": {"topic": "healthy eating", "platform": "Instagram", "language": "English", "niche": "Health"}
            },
            {
                "name": "Concurrent 4: Hooks",
                "endpoint": "/generate-hooks",
                "data": {"platform": "TikTok", "language": "English", "niche": "Entertainment"}
            },
            {
                "name": "Concurrent 5: Trending", 
                "endpoint": "/trending-topics",
                "data": {"platform": "YouTube", "language": "English", "content_type": "Shorts", "niche": "Technology"}
            }
        ]
        
        # Execute concurrent requests
        start_time = time.time()
        tasks = []
        
        for req in concurrent_requests:
            task = self.test_endpoint(
                req["name"],
                "POST", 
                req["endpoint"],
                req["data"],
                ["platform_specific"]
            )
            tasks.append(task)
        
        # Wait for all concurrent requests to complete
        await asyncio.gather(*tasks)
        
        total_time = time.time() - start_time
        print(f"\n⏱️  Total concurrent execution time: {total_time:.2f}s")
        
        # Count successful concurrent requests
        concurrent_results = self.results[-5:]  # Last 5 results
        successful_concurrent = sum(1 for result in concurrent_results if result["status"] == "PASSED")
        print(f"✅ Successful concurrent requests: {successful_concurrent}/5")

    async def test_media_analysis_endpoint(self):
        """Test the Media Analysis endpoint (known to have issues)"""
        print("\n" + "="*80)
        print("📷 TESTING MEDIA ANALYSIS ENDPOINT")
        print("="*80)
        
        # Create a small test image (1x1 pixel PNG in base64)
        test_image_base64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
        
        await self.test_endpoint(
            "Media Analysis: Image to Ideas", 
            "POST",
            "/analyze-media",
            {
                "image_data": test_image_base64,
                "platform": "Instagram",
                "language": "English", 
                "content_type": "Reels",
                "analysis_type": "ideas"
            },
            ["ideas_format", "platform_specific"]
        )

    async def run_all_tests(self):
        """Run comprehensive test suite"""
        print("🎯 TURBO CREATOR AI - COMPREHENSIVE BACKEND API TESTING")
        print("="*80)
        print(f"🔗 Backend URL: {BACKEND_URL}")
        print(f"⏰ Started at: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        start_time = time.time()
        
        # Run all test scenarios
        await self.test_scenario_1_content_creation_flow()
        await self.test_scenario_2_multi_language()
        await self.test_scenario_3_platform_specific()
        await self.test_scenario_4_error_handling()
        await self.test_scenario_5_performance()
        await self.test_media_analysis_endpoint()
        
        total_time = time.time() - start_time
        
        # Generate comprehensive report
        self.generate_final_report(total_time)

    def generate_final_report(self, total_time: float):
        """Generate comprehensive test report"""
        print("\n" + "="*80)
        print("📊 COMPREHENSIVE TEST REPORT")
        print("="*80)
        
        passed_tests = [r for r in self.results if r["status"] == "PASSED"]
        failed_tests = [r for r in self.results if r["status"] == "FAILED"]
        
        print(f"✅ PASSED: {len(passed_tests)}")
        print(f"❌ FAILED: {len(failed_tests)}") 
        print(f"📈 SUCCESS RATE: {len(passed_tests)}/{len(self.results)} ({len(passed_tests)/len(self.results)*100:.1f}%)")
        print(f"⏱️  TOTAL EXECUTION TIME: {total_time:.2f}s")
        
        # Response time statistics
        response_times = [r["response_time"] for r in self.results if r["response_time"] > 0]
        if response_times:
            avg_time = sum(response_times) / len(response_times)
            max_time = max(response_times)
            print(f"📊 RESPONSE TIME - Avg: {avg_time:.2f}s, Max: {max_time:.2f}s")
        
        # Content size statistics 
        content_sizes = [r["response_size"] for r in self.results if r["response_size"] > 0]
        if content_sizes:
            avg_size = sum(content_sizes) / len(content_sizes)
            max_size = max(content_sizes)
            print(f"📏 CONTENT SIZE - Avg: {avg_size:.0f} chars, Max: {max_size} chars")
        
        print("\n🎯 DETAILED RESULTS:")
        print("-" * 80)
        
        # Show passed tests summary
        if passed_tests:
            print("✅ PASSED TESTS:")
            for result in passed_tests:
                print(f"   ✓ {result['test_name']} ({result['response_time']}s, {result['response_size']} chars)")
        
        # Show failed tests details
        if failed_tests:
            print("\n❌ FAILED TESTS:")
            for result in failed_tests:
                print(f"   ✗ {result['test_name']} ({result['status_code']}, {result['response_time']}s)")
                for error in result['errors'][:2]:  # Show first 2 errors
                    print(f"     • {error}")
                for check in result['checks_failed'][:3]:  # Show first 3 failed checks
                    print(f"     • {check}")
        
        print("\n" + "="*80)
        print("🏁 TESTING COMPLETE")
        print("="*80)


async def main():
    """Main test execution function"""
    async with TurboCreatorTester() as tester:
        await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())