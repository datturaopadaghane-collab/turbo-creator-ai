#!/usr/bin/env python3
"""
Comprehensive backend API testing for Turbo Creator AI app
Tests all 7 API endpoints with real-world data
"""

import requests
import json
import sys
from typing import Dict, Any
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/app/frontend/.env')
BACKEND_URL = os.getenv('EXPO_PUBLIC_BACKEND_URL', 'https://creator-hub-661.preview.emergentagent.com')

class BackendTester:
    def __init__(self):
        self.base_url = f"{BACKEND_URL}/api"
        self.results = {}
        
    def log_test(self, endpoint: str, success: bool, response_data: Any = None, error: str = None):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {endpoint}")
        
        self.results[endpoint] = {
            'success': success,
            'response': response_data,
            'error': error
        }
        
        if success and response_data:
            print(f"   Response keys: {list(response_data.keys()) if isinstance(response_data, dict) else 'Non-dict response'}")
        elif error:
            print(f"   Error: {error}")
        print()

    def test_root_endpoint(self):
        """Test basic API connectivity"""
        try:
            response = requests.get(f"{self.base_url}/")
            if response.status_code == 200:
                data = response.json()
                self.log_test("GET /api/", True, data)
                return True
            else:
                self.log_test("GET /api/", False, error=f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("GET /api/", False, error=str(e))
            return False

    def test_generate_ideas(self):
        """Test POST /api/generate-ideas endpoint"""
        payload = {
            "topic": "fitness motivation", 
            "platform": "Instagram", 
            "language": "English"
        }
        
        try:
            response = requests.post(f"{self.base_url}/generate-ideas", json=payload, timeout=30)
            if response.status_code == 200:
                data = response.json()
                # Check if response has expected structure
                if 'ideas' in data and 'platform' in data and 'language' in data:
                    # Check if ideas content is meaningful (not empty)
                    if data['ideas'] and len(data['ideas'].strip()) > 50:
                        self.log_test("POST /api/generate-ideas", True, data)
                        return True
                    else:
                        self.log_test("POST /api/generate-ideas", False, error="Ideas content too short or empty")
                        return False
                else:
                    self.log_test("POST /api/generate-ideas", False, error=f"Missing required fields in response: {data}")
                    return False
            else:
                self.log_test("POST /api/generate-ideas", False, error=f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("POST /api/generate-ideas", False, error=str(e))
            return False

    def test_generate_script(self):
        """Test POST /api/generate-script endpoint"""
        payload = {
            "idea": "Morning workout routine", 
            "platform": "YouTube", 
            "language": "English"
        }
        
        try:
            response = requests.post(f"{self.base_url}/generate-script", json=payload, timeout=30)
            if response.status_code == 200:
                data = response.json()
                # Check if response has expected structure
                if 'script' in data and 'platform' in data and 'language' in data:
                    # Check if script contains expected elements (HOOK, SCENE)
                    script_content = data['script']
                    if 'HOOK' in script_content and 'SCENE' in script_content and len(script_content.strip()) > 100:
                        self.log_test("POST /api/generate-script", True, data)
                        return True
                    else:
                        self.log_test("POST /api/generate-script", False, error="Script missing HOOK/SCENE structure or too short")
                        return False
                else:
                    self.log_test("POST /api/generate-script", False, error=f"Missing required fields in response: {data}")
                    return False
            else:
                self.log_test("POST /api/generate-script", False, error=f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("POST /api/generate-script", False, error=str(e))
            return False

    def test_generate_caption(self):
        """Test POST /api/generate-caption endpoint"""
        payload = {
            "topic": "healthy eating", 
            "platform": "Instagram", 
            "language": "English"
        }
        
        try:
            response = requests.post(f"{self.base_url}/generate-caption", json=payload, timeout=30)
            if response.status_code == 200:
                data = response.json()
                # Check if response has expected structure
                if 'caption' in data and 'platform' in data and 'language' in data:
                    # Check if caption contains CAPTION and HASHTAGS
                    caption_content = data['caption']
                    if 'CAPTION' in caption_content and '#' in caption_content and len(caption_content.strip()) > 50:
                        self.log_test("POST /api/generate-caption", True, data)
                        return True
                    else:
                        self.log_test("POST /api/generate-caption", False, error="Caption missing CAPTION section or hashtags")
                        return False
                else:
                    self.log_test("POST /api/generate-caption", False, error=f"Missing required fields in response: {data}")
                    return False
            else:
                self.log_test("POST /api/generate-caption", False, error=f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("POST /api/generate-caption", False, error=str(e))
            return False

    def test_generate_thumbnail(self):
        """Test POST /api/generate-thumbnail endpoint"""
        payload = {
            "video_title": "How to lose weight fast", 
            "platform": "YouTube", 
            "language": "English"
        }
        
        try:
            response = requests.post(f"{self.base_url}/generate-thumbnail", json=payload, timeout=30)
            if response.status_code == 200:
                data = response.json()
                # Check if response has expected structure
                if 'thumbnail' in data and 'platform' in data and 'language' in data:
                    # Check if thumbnail contains TEXT and CONCEPT
                    thumbnail_content = data['thumbnail']
                    if 'THUMBNAIL TEXT' in thumbnail_content and 'THUMBNAIL CONCEPT' in thumbnail_content and len(thumbnail_content.strip()) > 50:
                        self.log_test("POST /api/generate-thumbnail", True, data)
                        return True
                    else:
                        self.log_test("POST /api/generate-thumbnail", False, error="Thumbnail missing TEXT/CONCEPT structure")
                        return False
                else:
                    self.log_test("POST /api/generate-thumbnail", False, error=f"Missing required fields in response: {data}")
                    return False
            else:
                self.log_test("POST /api/generate-thumbnail", False, error=f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("POST /api/generate-thumbnail", False, error=str(e))
            return False

    def test_generate_hooks(self):
        """Test POST /api/generate-hooks endpoint"""
        payload = {
            "platform": "TikTok", 
            "language": "English"
        }
        
        try:
            response = requests.post(f"{self.base_url}/generate-hooks", json=payload, timeout=30)
            if response.status_code == 200:
                data = response.json()
                # Check if response has expected structure
                if 'hooks' in data and 'platform' in data and 'language' in data:
                    # Check if hooks content contains numbered list
                    hooks_content = data['hooks']
                    if ('1.' in hooks_content or '1)' in hooks_content) and len(hooks_content.strip()) > 100:
                        self.log_test("POST /api/generate-hooks", True, data)
                        return True
                    else:
                        self.log_test("POST /api/generate-hooks", False, error="Hooks missing numbered list or too short")
                        return False
                else:
                    self.log_test("POST /api/generate-hooks", False, error=f"Missing required fields in response: {data}")
                    return False
            else:
                self.log_test("POST /api/generate-hooks", False, error=f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("POST /api/generate-hooks", False, error=str(e))
            return False

    def test_trending_topics(self):
        """Test POST /api/trending-topics endpoint"""
        payload = {
            "platform": "YouTube", 
            "language": "English"
        }
        
        try:
            response = requests.post(f"{self.base_url}/trending-topics", json=payload, timeout=30)
            if response.status_code == 200:
                data = response.json()
                # Check if response has expected structure
                if 'trending' in data and 'platform' in data and 'language' in data:
                    # Check if trending content contains numbered list
                    trending_content = data['trending']
                    if ('1.' in trending_content or '1)' in trending_content) and len(trending_content.strip()) > 100:
                        self.log_test("POST /api/trending-topics", True, data)
                        return True
                    else:
                        self.log_test("POST /api/trending-topics", False, error="Trending topics missing numbered list or too short")
                        return False
                else:
                    self.log_test("POST /api/trending-topics", False, error=f"Missing required fields in response: {data}")
                    return False
            else:
                self.log_test("POST /api/trending-topics", False, error=f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("POST /api/trending-topics", False, error=str(e))
            return False

    def test_content_planner(self):
        """Test POST /api/content-planner endpoint"""
        payload = {
            "platform": "Instagram", 
            "niche": "fitness", 
            "language": "English"
        }
        
        try:
            response = requests.post(f"{self.base_url}/content-planner", json=payload, timeout=30)
            if response.status_code == 200:
                data = response.json()
                # Check if response has expected structure
                if 'plan' in data and 'platform' in data and 'niche' in data and 'language' in data:
                    # Check if plan contains days of the week
                    plan_content = data['plan']
                    days_present = all(day in plan_content for day in ['MONDAY', 'TUESDAY', 'WEDNESDAY', 'THURSDAY', 'FRIDAY', 'SATURDAY', 'SUNDAY'])
                    if days_present and len(plan_content.strip()) > 200:
                        self.log_test("POST /api/content-planner", True, data)
                        return True
                    else:
                        self.log_test("POST /api/content-planner", False, error="Content plan missing all days or too short")
                        return False
                else:
                    self.log_test("POST /api/content-planner", False, error=f"Missing required fields in response: {data}")
                    return False
            else:
                self.log_test("POST /api/content-planner", False, error=f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("POST /api/content-planner", False, error=str(e))
            return False

    def run_all_tests(self):
        """Run all backend tests"""
        print("="*60)
        print("TURBO CREATOR AI - BACKEND API TESTING")
        print("="*60)
        print(f"Testing backend at: {self.base_url}")
        print()

        tests = [
            ("API Connectivity", self.test_root_endpoint),
            ("Content Ideas Generator", self.test_generate_ideas),
            ("Script Generator", self.test_generate_script),
            ("Caption + Hashtags Generator", self.test_generate_caption),
            ("Thumbnail Idea Generator", self.test_generate_thumbnail),
            ("Viral Hooks Generator", self.test_generate_hooks),
            ("Trending Topics Finder", self.test_trending_topics),
            ("Content Planner", self.test_content_planner)
        ]

        passed = 0
        failed = 0
        
        for test_name, test_func in tests:
            print(f"Testing {test_name}...")
            success = test_func()
            if success:
                passed += 1
            else:
                failed += 1

        print("="*60)
        print(f"SUMMARY: {passed} PASSED, {failed} FAILED")
        print("="*60)
        
        return passed, failed, self.results

if __name__ == "__main__":
    tester = BackendTester()
    passed, failed, results = tester.run_all_tests()
    
    # Exit with error code if any tests failed
    sys.exit(0 if failed == 0 else 1)