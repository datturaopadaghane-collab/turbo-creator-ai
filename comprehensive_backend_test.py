#!/usr/bin/env python3
"""
Comprehensive backend API testing for Turbo Creator AI app
Tests all endpoints as specified in the review request
"""

import requests
import json
import sys
from typing import Dict, Any
import os
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/app/frontend/.env')
BACKEND_URL = os.getenv('EXPO_PUBLIC_BACKEND_URL', 'https://creator-hub-661.preview.emergentagent.com')

class ComprehensiveBackendTester:
    def __init__(self):
        self.base_url = f"{BACKEND_URL}/api"
        self.results = {}
        self.passed = 0
        self.failed = 0
        
    def log_test(self, test_name: str, success: bool, response_data: Any = None, error: str = None, status_code: int = None):
        """Log test results with detailed information"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        
        self.results[test_name] = {
            'success': success,
            'response': response_data,
            'error': error,
            'status_code': status_code
        }
        
        if success and response_data:
            print(f"   Status: {status_code}")
            print(f"   Response keys: {list(response_data.keys()) if isinstance(response_data, dict) else 'Non-dict response'}")
            if isinstance(response_data, dict):
                # Show content length for key fields
                for key in ['ideas', 'script', 'caption', 'thumbnail', 'hooks', 'trending', 'plan']:
                    if key in response_data and isinstance(response_data[key], str):
                        print(f"   {key.upper()} length: {len(response_data[key])} chars")
        elif error:
            print(f"   Status: {status_code}")
            print(f"   Error: {error}")
        print()
        
        if success:
            self.passed += 1
        else:
            self.failed += 1

    def test_1_content_ideas_generator(self):
        """Test 1: Content Ideas Generator"""
        print("TEST 1: Content Ideas Generator")
        
        # Test with different platforms and parameters as specified
        test_cases = [
            {"topic": "fitness tips", "platform": "Instagram", "language": "English", "content_type": None, "niche": "Fitness"},
            {"topic": "cooking recipes", "platform": "YouTube", "language": "Hindi", "content_type": "Shorts", "niche": "Food"},
            {"topic": "tech reviews", "platform": "YouTube", "language": "English", "content_type": "Long Video", "niche": "Technology"},
            {"topic": "dance moves", "platform": "TikTok", "language": "English", "content_type": None, "niche": "Entertainment"},
            {"topic": "travel tips", "platform": "Facebook", "language": "English", "content_type": None, "niche": "Travel"}
        ]
        
        for i, payload in enumerate(test_cases, 1):
            platform = payload["platform"]
            content_type = payload.get("content_type", "None")
            try:
                response = requests.post(f"{self.base_url}/generate-ideas", json=payload, timeout=45)
                
                if response.status_code == 200:
                    data = response.json()
                    # Verify output format is platform-specific
                    required_fields = ['ideas', 'platform', 'language']
                    if all(field in data for field in required_fields):
                        ideas_content = data['ideas']
                        
                        # Platform-specific checks
                        if platform == "Instagram":
                            # Should have Hook, Scene, Description for Instagram Reels
                            if 'Hook' in ideas_content and 'Scene' in ideas_content and len(ideas_content) > 200:
                                self.log_test(f"Test 1.{i}: {platform} ({content_type}) Content Ideas", True, data, status_code=200)
                            else:
                                self.log_test(f"Test 1.{i}: {platform} ({content_type}) Content Ideas", False, 
                                            error="Instagram ideas missing Hook/Scene structure", status_code=200)
                        else:
                            # General content check for other platforms
                            if len(ideas_content) > 100:
                                self.log_test(f"Test 1.{i}: {platform} ({content_type}) Content Ideas", True, data, status_code=200)
                            else:
                                self.log_test(f"Test 1.{i}: {platform} ({content_type}) Content Ideas", False, 
                                            error="Ideas content too short", status_code=200)
                    else:
                        self.log_test(f"Test 1.{i}: {platform} ({content_type}) Content Ideas", False, 
                                    error=f"Missing required fields: {required_fields}", status_code=200)
                else:
                    self.log_test(f"Test 1.{i}: {platform} ({content_type}) Content Ideas", False, 
                                error=f"HTTP Error: {response.text[:200]}", status_code=response.status_code)
                                
            except requests.exceptions.Timeout:
                self.log_test(f"Test 1.{i}: {platform} ({content_type}) Content Ideas", False, 
                            error="Request timeout (45s)", status_code=None)
            except Exception as e:
                self.log_test(f"Test 1.{i}: {platform} ({content_type}) Content Ideas", False, 
                            error=str(e), status_code=None)

    def test_2_script_generator(self):
        """Test 2: Script Generator"""
        print("TEST 2: Script Generator")
        
        payload = {
            "idea": "morning workout routine", 
            "platform": "YouTube", 
            "language": "English", 
            "content_type": "Shorts", 
            "niche": "Fitness"
        }
        
        try:
            response = requests.post(f"{self.base_url}/generate-script", json=payload, timeout=45)
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ['script', 'platform', 'language']
                
                if all(field in data for field in required_fields):
                    script_content = data['script']
                    # Verify script has Hook, Scene 1, Scene 2, Scene 3
                    required_sections = ['HOOK', 'SCENE 1', 'SCENE 2', 'SCENE 3']
                    if all(section in script_content for section in required_sections):
                        self.log_test("Test 2: Script Generator (YouTube Shorts)", True, data, status_code=200)
                    else:
                        missing = [s for s in required_sections if s not in script_content]
                        self.log_test("Test 2: Script Generator (YouTube Shorts)", False, 
                                    error=f"Missing sections: {missing}", status_code=200)
                else:
                    self.log_test("Test 2: Script Generator (YouTube Shorts)", False, 
                                error=f"Missing required fields: {required_fields}", status_code=200)
            else:
                self.log_test("Test 2: Script Generator (YouTube Shorts)", False, 
                            error=f"HTTP Error: {response.text[:200]}", status_code=response.status_code)
                            
        except requests.exceptions.Timeout:
            self.log_test("Test 2: Script Generator (YouTube Shorts)", False, 
                        error="Request timeout (45s)", status_code=None)
        except Exception as e:
            self.log_test("Test 2: Script Generator (YouTube Shorts)", False, 
                        error=str(e), status_code=None)

    def test_3_caption_hashtags(self):
        """Test 3: Caption + Hashtags"""
        print("TEST 3: Caption + Hashtags Generator")
        
        payload = {
            "topic": "healthy eating", 
            "platform": "Instagram", 
            "language": "English", 
            "content_type": None, 
            "niche": "Lifestyle"
        }
        
        try:
            response = requests.post(f"{self.base_url}/generate-caption", json=payload, timeout=45)
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ['caption', 'platform', 'language']
                
                if all(field in data for field in required_fields):
                    caption_content = data['caption']
                    # Verify caption and hashtags are included
                    if 'CAPTION' in caption_content and '#' in caption_content:
                        self.log_test("Test 3: Caption + Hashtags Generator", True, data, status_code=200)
                    else:
                        self.log_test("Test 3: Caption + Hashtags Generator", False, 
                                    error="Missing CAPTION section or hashtags", status_code=200)
                else:
                    self.log_test("Test 3: Caption + Hashtags Generator", False, 
                                error=f"Missing required fields: {required_fields}", status_code=200)
            else:
                self.log_test("Test 3: Caption + Hashtags Generator", False, 
                            error=f"HTTP Error: {response.text[:200]}", status_code=response.status_code)
                            
        except requests.exceptions.Timeout:
            self.log_test("Test 3: Caption + Hashtags Generator", False, 
                        error="Request timeout (45s)", status_code=None)
        except Exception as e:
            self.log_test("Test 3: Caption + Hashtags Generator", False, 
                        error=str(e), status_code=None)

    def test_4_thumbnail_generator(self):
        """Test 4: Thumbnail Generator"""
        print("TEST 4: Thumbnail Generator")
        
        payload = {
            "video_title": "10 Push-up Variations", 
            "platform": "YouTube", 
            "language": "English", 
            "content_type": "Long Video", 
            "niche": "Fitness"
        }
        
        try:
            response = requests.post(f"{self.base_url}/generate-thumbnail", json=payload, timeout=45)
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ['thumbnail', 'platform', 'language']
                
                if all(field in data for field in required_fields):
                    thumbnail_content = data['thumbnail']
                    # Verify thumbnail text and concept
                    if 'THUMBNAIL TEXT' in thumbnail_content and 'THUMBNAIL CONCEPT' in thumbnail_content:
                        self.log_test("Test 4: Thumbnail Generator", True, data, status_code=200)
                    else:
                        self.log_test("Test 4: Thumbnail Generator", False, 
                                    error="Missing THUMBNAIL TEXT or THUMBNAIL CONCEPT", status_code=200)
                else:
                    self.log_test("Test 4: Thumbnail Generator", False, 
                                error=f"Missing required fields: {required_fields}", status_code=200)
            else:
                self.log_test("Test 4: Thumbnail Generator", False, 
                            error=f"HTTP Error: {response.text[:200]}", status_code=response.status_code)
                            
        except requests.exceptions.Timeout:
            self.log_test("Test 4: Thumbnail Generator", False, 
                        error="Request timeout (45s)", status_code=None)
        except Exception as e:
            self.log_test("Test 4: Thumbnail Generator", False, 
                        error=str(e), status_code=None)

    def test_5_viral_hooks(self):
        """Test 5: Viral Hooks"""
        print("TEST 5: Viral Hooks Generator")
        
        payload = {
            "platform": "TikTok", 
            "language": "English", 
            "content_type": None, 
            "niche": "Comedy"
        }
        
        try:
            response = requests.post(f"{self.base_url}/generate-hooks", json=payload, timeout=45)
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ['hooks', 'platform', 'language']
                
                if all(field in data for field in required_fields):
                    hooks_content = data['hooks']
                    # Verify 10 hooks generated (numbered list)
                    if ('1.' in hooks_content or '1)' in hooks_content) and len(hooks_content.split('\n')) >= 8:
                        self.log_test("Test 5: Viral Hooks Generator", True, data, status_code=200)
                    else:
                        self.log_test("Test 5: Viral Hooks Generator", False, 
                                    error="Missing numbered list format or insufficient hooks", status_code=200)
                else:
                    self.log_test("Test 5: Viral Hooks Generator", False, 
                                error=f"Missing required fields: {required_fields}", status_code=200)
            else:
                self.log_test("Test 5: Viral Hooks Generator", False, 
                            error=f"HTTP Error: {response.text[:200]}", status_code=response.status_code)
                            
        except requests.exceptions.Timeout:
            self.log_test("Test 5: Viral Hooks Generator", False, 
                        error="Request timeout (45s)", status_code=None)
        except Exception as e:
            self.log_test("Test 5: Viral Hooks Generator", False, 
                        error=str(e), status_code=None)

    def test_6_trending_topics(self):
        """Test 6: Trending Topics"""
        print("TEST 6: Trending Topics Finder")
        
        payload = {
            "platform": "YouTube", 
            "language": "English", 
            "content_type": "Shorts", 
            "niche": "Gaming"
        }
        
        try:
            response = requests.post(f"{self.base_url}/trending-topics", json=payload, timeout=45)
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ['trending', 'platform', 'language']
                
                if all(field in data for field in required_fields):
                    trending_content = data['trending']
                    # Verify trending topics list
                    if ('1.' in trending_content or '1)' in trending_content) and len(trending_content) > 100:
                        self.log_test("Test 6: Trending Topics Finder", True, data, status_code=200)
                    else:
                        self.log_test("Test 6: Trending Topics Finder", False, 
                                    error="Missing numbered list or content too short", status_code=200)
                else:
                    self.log_test("Test 6: Trending Topics Finder", False, 
                                error=f"Missing required fields: {required_fields}", status_code=200)
            else:
                self.log_test("Test 6: Trending Topics Finder", False, 
                            error=f"HTTP Error: {response.text[:200]}", status_code=response.status_code)
                            
        except requests.exceptions.Timeout:
            self.log_test("Test 6: Trending Topics Finder", False, 
                        error="Request timeout (45s)", status_code=None)
        except Exception as e:
            self.log_test("Test 6: Trending Topics Finder", False, 
                        error=str(e), status_code=None)

    def test_7_content_planner(self):
        """Test 7: Content Planner"""
        print("TEST 7: Content Planner")
        
        payload = {
            "platform": "Instagram", 
            "niche": "Fitness", 
            "language": "English", 
            "content_type": None
        }
        
        try:
            response = requests.post(f"{self.base_url}/content-planner", json=payload, timeout=45)
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ['plan', 'platform', 'niche', 'language']
                
                if all(field in data for field in required_fields):
                    plan_content = data['plan']
                    # Verify weekly plan (Monday-Sunday)
                    days = ['MONDAY', 'TUESDAY', 'WEDNESDAY', 'THURSDAY', 'FRIDAY', 'SATURDAY', 'SUNDAY']
                    if all(day in plan_content for day in days):
                        self.log_test("Test 7: Content Planner", True, data, status_code=200)
                    else:
                        missing_days = [day for day in days if day not in plan_content]
                        self.log_test("Test 7: Content Planner", False, 
                                    error=f"Missing days: {missing_days}", status_code=200)
                else:
                    self.log_test("Test 7: Content Planner", False, 
                                error=f"Missing required fields: {required_fields}", status_code=200)
            else:
                self.log_test("Test 7: Content Planner", False, 
                            error=f"HTTP Error: {response.text[:200]}", status_code=response.status_code)
                            
        except requests.exceptions.Timeout:
            self.log_test("Test 7: Content Planner", False, 
                        error="Request timeout (45s)", status_code=None)
        except Exception as e:
            self.log_test("Test 7: Content Planner", False, 
                        error=str(e), status_code=None)

    def test_8_media_analysis(self):
        """Test 8: Media Analysis (if endpoint exists)"""
        print("TEST 8: Media Analysis")
        
        # Sample base64 image (small 1x1 pixel PNG)
        sample_base64 = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg=="
        
        payload = {
            "image_data": sample_base64,
            "platform": "Instagram",
            "language": "English",
            "content_type": None,
            "analysis_type": "ideas"
        }
        
        try:
            response = requests.post(f"{self.base_url}/analyze-media", json=payload, timeout=45)
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ['content', 'platform', 'language', 'analysis_type']
                
                if all(field in data for field in required_fields):
                    self.log_test("Test 8: Media Analysis", True, data, status_code=200)
                else:
                    self.log_test("Test 8: Media Analysis", False, 
                                error=f"Missing required fields: {required_fields}", status_code=200)
            else:
                self.log_test("Test 8: Media Analysis", False, 
                            error=f"HTTP Error: {response.text[:200]}", status_code=response.status_code)
                            
        except requests.exceptions.Timeout:
            self.log_test("Test 8: Media Analysis", False, 
                        error="Request timeout (45s)", status_code=None)
        except Exception as e:
            self.log_test("Test 8: Media Analysis", False, 
                        error=str(e), status_code=None)

    def test_api_connectivity(self):
        """Test basic API connectivity"""
        print("API CONNECTIVITY TEST")
        
        try:
            response = requests.get(f"{self.base_url}/", timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.log_test("API Connectivity", True, data, status_code=200)
                return True
            else:
                self.log_test("API Connectivity", False, 
                            error=f"HTTP Error: {response.text}", status_code=response.status_code)
                return False
        except Exception as e:
            self.log_test("API Connectivity", False, error=str(e), status_code=None)
            return False

    def run_comprehensive_test(self):
        """Run all comprehensive tests as specified in review"""
        print("="*80)
        print("TURBO CREATOR AI - COMPREHENSIVE BACKEND API TESTING")
        print("="*80)
        print(f"Testing backend at: {self.base_url}")
        print(f"Test specifications from review request")
        print()
        
        start_time = time.time()
        
        # Test API connectivity first
        if not self.test_api_connectivity():
            print("❌ API not reachable. Stopping tests.")
            return self.passed, self.failed, self.results
        
        print()
        
        # Run all tests as specified in the review
        self.test_1_content_ideas_generator()
        self.test_2_script_generator()
        self.test_3_caption_hashtags()
        self.test_4_thumbnail_generator()
        self.test_5_viral_hooks()
        self.test_6_trending_topics()
        self.test_7_content_planner()
        self.test_8_media_analysis()
        
        end_time = time.time()
        
        print("="*80)
        print(f"COMPREHENSIVE TEST SUMMARY")
        print("="*80)
        print(f"Total Tests: {self.passed + self.failed}")
        print(f"✅ PASSED: {self.passed}")
        print(f"❌ FAILED: {self.failed}")
        print(f"⏱️  Total Time: {end_time - start_time:.2f} seconds")
        print("="*80)
        
        return self.passed, self.failed, self.results

if __name__ == "__main__":
    tester = ComprehensiveBackendTester()
    passed, failed, results = tester.run_comprehensive_test()
    
    # Exit with error code if any tests failed
    sys.exit(0 if failed == 0 else 1)