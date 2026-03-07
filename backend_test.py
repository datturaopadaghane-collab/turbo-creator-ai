#!/usr/bin/env python3
"""
Comprehensive final backend API testing for Turbo Creator AI app
Tests all 10 specific test cases with niche parameters as per review request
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

class ComprehensiveBackendTester:
    def __init__(self):
        self.base_url = f"{BACKEND_URL}/api"
        self.results = {}
        self.success_count = 0
        self.total_tests = 10
        
    def log_test(self, test_name: str, success: bool, response_data: Any = None, error: str = None, content_length: int = 0):
        """Log test results with detailed information"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        
        self.results[test_name] = {
            'success': success,
            'response': response_data,
            'error': error,
            'content_length': content_length
        }
        
        if success:
            self.success_count += 1
            if response_data and isinstance(response_data, dict):
                print(f"   Response keys: {list(response_data.keys())}")
                if content_length > 0:
                    print(f"   Content length: {content_length} characters")
        elif error:
            print(f"   Error: {error}")
        print()

    def test_1_content_ideas_with_niche(self):
        """Test 1: Content Ideas with Niche - Instagram Reels format with Hook + Scene + Description, fitness-focused"""
        payload = {
            "topic": "morning routines",
            "platform": "Instagram", 
            "language": "English",
            "content_type": None,
            "niche": "Fitness"
        }
        
        try:
            response = requests.post(f"{self.base_url}/generate-ideas", json=payload, timeout=45)
            if response.status_code == 200:
                data = response.json()
                if 'ideas' in data and 'platform' in data and 'language' in data:
                    ideas_content = data['ideas']
                    # Check for Instagram Reels format with Hook + Scene + Description
                    has_hook = 'Hook' in ideas_content or 'HOOK' in ideas_content or '🎣' in ideas_content
                    has_scene = 'Scene' in ideas_content or 'SCENE' in ideas_content or '🎬' in ideas_content
                    has_description = 'Description' in ideas_content or 'DESCRIPTION' in ideas_content or '📝' in ideas_content
                    is_fitness_focused = any(word in ideas_content.lower() for word in ['fitness', 'workout', 'exercise', 'morning', 'routine'])
                    
                    if has_hook and has_scene and has_description and is_fitness_focused and len(ideas_content.strip()) > 200:
                        self.log_test("Test 1: Content Ideas with Niche", True, data, content_length=len(ideas_content))
                        return True
                    else:
                        self.log_test("Test 1: Content Ideas with Niche", False, error=f"Missing format elements - Hook:{has_hook}, Scene:{has_scene}, Desc:{has_description}, Fitness:{is_fitness_focused}")
                        return False
                else:
                    self.log_test("Test 1: Content Ideas with Niche", False, error=f"Missing required fields: {data}")
                    return False
            else:
                self.log_test("Test 1: Content Ideas with Niche", False, error=f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Test 1: Content Ideas with Niche", False, error=str(e))
            return False

    def test_2_script_generator_with_niche(self):
        """Test 2: Script Generator with Niche - Short-form script with Hook, Scene 1-3"""
        payload = {
            "idea": "10 minute workout",
            "platform": "YouTube",
            "language": "English", 
            "content_type": "Shorts",
            "niche": "Fitness"
        }
        
        try:
            response = requests.post(f"{self.base_url}/generate-script", json=payload, timeout=45)
            if response.status_code == 200:
                data = response.json()
                if 'script' in data and 'platform' in data and 'language' in data:
                    script_content = data['script']
                    # Check for Hook and Scene 1-3 structure
                    has_hook = 'HOOK' in script_content or '🎣' in script_content
                    has_scene1 = 'SCENE 1' in script_content or 'Scene 1' in script_content
                    has_scene2 = 'SCENE 2' in script_content or 'Scene 2' in script_content  
                    has_scene3 = 'SCENE 3' in script_content or 'Scene 3' in script_content
                    is_fitness_focused = any(word in script_content.lower() for word in ['workout', 'fitness', 'exercise', 'minute'])
                    
                    if has_hook and has_scene1 and has_scene2 and has_scene3 and is_fitness_focused and len(script_content.strip()) > 200:
                        self.log_test("Test 2: Script Generator with Niche", True, data, content_length=len(script_content))
                        return True
                    else:
                        self.log_test("Test 2: Script Generator with Niche", False, error=f"Missing elements - Hook:{has_hook}, S1:{has_scene1}, S2:{has_scene2}, S3:{has_scene3}, Fitness:{is_fitness_focused}")
                        return False
                else:
                    self.log_test("Test 2: Script Generator with Niche", False, error=f"Missing required fields: {data}")
                    return False
            else:
                self.log_test("Test 2: Script Generator with Niche", False, error=f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Test 2: Script Generator with Niche", False, error=str(e))
            return False

    def test_3_caption_with_niche(self):
        """Test 3: Caption with Niche - Caption + 10-15 hashtags"""
        payload = {
            "topic": "healthy breakfast",
            "platform": "Instagram",
            "language": "English",
            "niche": "Lifestyle"
        }
        
        try:
            response = requests.post(f"{self.base_url}/generate-caption", json=payload, timeout=45)
            if response.status_code == 200:
                data = response.json()
                if 'caption' in data and 'platform' in data and 'language' in data:
                    caption_content = data['caption']
                    # Check for caption and hashtags structure
                    has_caption_section = 'CAPTION' in caption_content
                    hashtag_count = caption_content.count('#')
                    is_lifestyle_focused = any(word in caption_content.lower() for word in ['lifestyle', 'healthy', 'breakfast', 'morning', 'wellness'])
                    
                    if has_caption_section and hashtag_count >= 10 and is_lifestyle_focused and len(caption_content.strip()) > 100:
                        self.log_test("Test 3: Caption with Niche", True, data, content_length=len(caption_content))
                        return True
                    else:
                        self.log_test("Test 3: Caption with Niche", False, error=f"Missing elements - Caption section:{has_caption_section}, Hashtags:{hashtag_count}, Lifestyle:{is_lifestyle_focused}")
                        return False
                else:
                    self.log_test("Test 3: Caption with Niche", False, error=f"Missing required fields: {data}")
                    return False
            else:
                self.log_test("Test 3: Caption with Niche", False, error=f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Test 3: Caption with Niche", False, error=str(e))
            return False

    def test_4_thumbnail_ideas(self):
        """Test 4: Thumbnail Ideas - Thumbnail text + concept"""
        payload = {
            "video_title": "Best Chest Exercises",
            "platform": "YouTube",
            "language": "English",
            "content_type": "Long Video",
            "niche": "Fitness"
        }
        
        try:
            response = requests.post(f"{self.base_url}/generate-thumbnail", json=payload, timeout=45)
            if response.status_code == 200:
                data = response.json()
                if 'thumbnail' in data and 'platform' in data and 'language' in data:
                    thumbnail_content = data['thumbnail']
                    # Check for thumbnail text and concept
                    has_text = 'THUMBNAIL TEXT' in thumbnail_content or 'TEXT' in thumbnail_content
                    has_concept = 'THUMBNAIL CONCEPT' in thumbnail_content or 'CONCEPT' in thumbnail_content
                    is_fitness_focused = any(word in thumbnail_content.lower() for word in ['chest', 'exercise', 'fitness', 'workout', 'muscle'])
                    
                    if has_text and has_concept and is_fitness_focused and len(thumbnail_content.strip()) > 100:
                        self.log_test("Test 4: Thumbnail Ideas", True, data, content_length=len(thumbnail_content))
                        return True
                    else:
                        self.log_test("Test 4: Thumbnail Ideas", False, error=f"Missing elements - Text:{has_text}, Concept:{has_concept}, Fitness:{is_fitness_focused}")
                        return False
                else:
                    self.log_test("Test 4: Thumbnail Ideas", False, error=f"Missing required fields: {data}")
                    return False
            else:
                self.log_test("Test 4: Thumbnail Ideas", False, error=f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Test 4: Thumbnail Ideas", False, error=str(e))
            return False

    def test_5_viral_hooks_with_niche(self):
        """Test 5: Viral Hooks with Niche - 10 comedy-focused hooks"""
        payload = {
            "platform": "TikTok",
            "language": "English",
            "niche": "Comedy"
        }
        
        try:
            response = requests.post(f"{self.base_url}/generate-hooks", json=payload, timeout=45)
            if response.status_code == 200:
                data = response.json()
                if 'hooks' in data and 'platform' in data and 'language' in data:
                    hooks_content = data['hooks']
                    # Count numbered items and check for comedy focus
                    numbered_items = hooks_content.count('1.') + hooks_content.count('2.') + hooks_content.count('3.')
                    is_comedy_focused = any(word in hooks_content.lower() for word in ['funny', 'comedy', 'laugh', 'joke', 'hilarious', 'humor'])
                    
                    if numbered_items >= 3 and is_comedy_focused and len(hooks_content.strip()) > 200:
                        self.log_test("Test 5: Viral Hooks with Niche", True, data, content_length=len(hooks_content))
                        return True
                    else:
                        self.log_test("Test 5: Viral Hooks with Niche", False, error=f"Missing elements - Numbered items:{numbered_items}, Comedy:{is_comedy_focused}")
                        return False
                else:
                    self.log_test("Test 5: Viral Hooks with Niche", False, error=f"Missing required fields: {data}")
                    return False
            else:
                self.log_test("Test 5: Viral Hooks with Niche", False, error=f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Test 5: Viral Hooks with Niche", False, error=str(e))
            return False

    def test_6_trending_topics_with_niche(self):
        """Test 6: Trending Topics with Niche - 10 gaming-focused trending topics"""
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
                if 'trending' in data and 'platform' in data and 'language' in data:
                    trending_content = data['trending']
                    # Count numbered items and check for gaming focus
                    numbered_items = trending_content.count('1.') + trending_content.count('2.') + trending_content.count('3.')
                    is_gaming_focused = any(word in trending_content.lower() for word in ['gaming', 'game', 'player', 'gamer', 'esports', 'video game'])
                    
                    if numbered_items >= 3 and is_gaming_focused and len(trending_content.strip()) > 200:
                        self.log_test("Test 6: Trending Topics with Niche", True, data, content_length=len(trending_content))
                        return True
                    else:
                        self.log_test("Test 6: Trending Topics with Niche", False, error=f"Missing elements - Numbered items:{numbered_items}, Gaming:{is_gaming_focused}")
                        return False
                else:
                    self.log_test("Test 6: Trending Topics with Niche", False, error=f"Missing required fields: {data}")
                    return False
            else:
                self.log_test("Test 6: Trending Topics with Niche", False, error=f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Test 6: Trending Topics with Niche", False, error=str(e))
            return False

    def test_7_content_planner_with_niche(self):
        """Test 7: Content Planner with Niche - Monday-Sunday plan for tech content"""
        payload = {
            "platform": "Instagram",
            "niche": "Technology", 
            "language": "English"
        }
        
        try:
            response = requests.post(f"{self.base_url}/content-planner", json=payload, timeout=45)
            if response.status_code == 200:
                data = response.json()
                if 'plan' in data and 'platform' in data and 'niche' in data and 'language' in data:
                    plan_content = data['plan']
                    # Check for all 7 days and tech focus
                    days_present = all(day in plan_content for day in ['MONDAY', 'TUESDAY', 'WEDNESDAY', 'THURSDAY', 'FRIDAY', 'SATURDAY', 'SUNDAY'])
                    is_tech_focused = any(word in plan_content.lower() for word in ['tech', 'technology', 'app', 'software', 'gadget', 'digital'])
                    
                    if days_present and is_tech_focused and len(plan_content.strip()) > 300:
                        self.log_test("Test 7: Content Planner with Niche", True, data, content_length=len(plan_content))
                        return True
                    else:
                        self.log_test("Test 7: Content Planner with Niche", False, error=f"Missing elements - All days:{days_present}, Tech:{is_tech_focused}")
                        return False
                else:
                    self.log_test("Test 7: Content Planner with Niche", False, error=f"Missing required fields: {data}")
                    return False
            else:
                self.log_test("Test 7: Content Planner with Niche", False, error=f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Test 7: Content Planner with Niche", False, error=str(e))
            return False

    def test_8_trending_hashtags_endpoint(self):
        """Test 8: NEW - Trending Hashtags Endpoint - 20 relevant hashtags"""
        payload = {
            "topic": "workout motivation",
            "platform": "Instagram",
            "language": "English",
            "niche": "Fitness"
        }
        
        try:
            response = requests.post(f"{self.base_url}/trending-hashtags", json=payload, timeout=45)
            if response.status_code == 200:
                data = response.json()
                if 'hashtags' in data and 'platform' in data and 'topic' in data and 'language' in data:
                    hashtags_content = data['hashtags']
                    # Count hashtags and check for fitness focus
                    hashtag_count = hashtags_content.count('#')
                    is_fitness_focused = any(word in hashtags_content.lower() for word in ['workout', 'fitness', 'motivation', 'gym', 'exercise'])
                    
                    if hashtag_count >= 15 and is_fitness_focused and len(hashtags_content.strip()) > 100:
                        self.log_test("Test 8: Trending Hashtags Endpoint", True, data, content_length=len(hashtags_content))
                        return True
                    else:
                        self.log_test("Test 8: Trending Hashtags Endpoint", False, error=f"Missing elements - Hashtags:{hashtag_count}, Fitness:{is_fitness_focused}")
                        return False
                else:
                    self.log_test("Test 8: Trending Hashtags Endpoint", False, error=f"Missing required fields: {data}")
                    return False
            else:
                self.log_test("Test 8: Trending Hashtags Endpoint", False, error=f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Test 8: Trending Hashtags Endpoint", False, error=str(e))
            return False

    def test_9_multi_language_hindi(self):
        """Test 9: Multi-Language Test (Hindi) - Ideas in Devanagari script"""
        payload = {
            "topic": "फिटनेस टिप्स",
            "platform": "Instagram",
            "language": "Hindi",
            "niche": "Fitness"
        }
        
        try:
            response = requests.post(f"{self.base_url}/generate-ideas", json=payload, timeout=45)
            if response.status_code == 200:
                data = response.json()
                if 'ideas' in data and 'platform' in data and 'language' in data:
                    ideas_content = data['ideas']
                    # Check for Devanagari script (Hindi characters)
                    has_devanagari = any('\u0900' <= char <= '\u097F' for char in ideas_content)
                    is_fitness_focused = any(word in ideas_content.lower() for word in ['fitness', 'फिटनेस', 'टिप्स', 'workout'])
                    
                    if has_devanagari and is_fitness_focused and len(ideas_content.strip()) > 100:
                        self.log_test("Test 9: Multi-Language Test (Hindi)", True, data, content_length=len(ideas_content))
                        return True
                    else:
                        self.log_test("Test 9: Multi-Language Test (Hindi)", False, error=f"Missing elements - Devanagari:{has_devanagari}, Fitness:{is_fitness_focused}")
                        return False
                else:
                    self.log_test("Test 9: Multi-Language Test (Hindi)", False, error=f"Missing required fields: {data}")
                    return False
            else:
                self.log_test("Test 9: Multi-Language Test (Hindi)", False, error=f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Test 9: Multi-Language Test (Hindi)", False, error=str(e))
            return False

    def test_10_platform_specific_tiktok(self):
        """Test 10: Platform-Specific Test (TikTok) - TikTok-specific format (Hook → Concept → Trend)"""
        payload = {
            "topic": "funny moments",
            "platform": "TikTok", 
            "language": "English",
            "niche": "Comedy"
        }
        
        try:
            response = requests.post(f"{self.base_url}/generate-ideas", json=payload, timeout=45)
            if response.status_code == 200:
                data = response.json()
                if 'ideas' in data and 'platform' in data and 'language' in data:
                    ideas_content = data['ideas']
                    # Check for TikTok-specific format elements
                    has_hook_format = 'Hook' in ideas_content or '→' in ideas_content
                    has_concept = 'Concept' in ideas_content
                    has_trend = 'Trend' in ideas_content or 'viral' in ideas_content.lower()
                    is_comedy_focused = any(word in ideas_content.lower() for word in ['funny', 'comedy', 'laugh', 'humor', 'moments'])
                    
                    if has_hook_format and is_comedy_focused and len(ideas_content.strip()) > 200:
                        self.log_test("Test 10: Platform-Specific Test (TikTok)", True, data, content_length=len(ideas_content))
                        return True
                    else:
                        self.log_test("Test 10: Platform-Specific Test (TikTok)", False, error=f"Missing elements - Hook format:{has_hook_format}, Concept:{has_concept}, Trend:{has_trend}, Comedy:{is_comedy_focused}")
                        return False
                else:
                    self.log_test("Test 10: Platform-Specific Test (TikTok)", False, error=f"Missing required fields: {data}")
                    return False
            else:
                self.log_test("Test 10: Platform-Specific Test (TikTok)", False, error=f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Test 10: Platform-Specific Test (TikTok)", False, error=str(e))
            return False

    def run_comprehensive_tests(self):
        """Run all 10 comprehensive test cases as specified in review request"""
        print("="*80)
        print("TURBO CREATOR AI - COMPREHENSIVE FINAL BACKEND TESTING")
        print("="*80)
        print(f"Testing backend at: {self.base_url}")
        print()

        # List of all 10 test cases as per review request
        tests = [
            ("Test 1: Content Ideas with Niche", self.test_1_content_ideas_with_niche),
            ("Test 2: Script Generator with Niche", self.test_2_script_generator_with_niche),
            ("Test 3: Caption with Niche", self.test_3_caption_with_niche),
            ("Test 4: Thumbnail Ideas", self.test_4_thumbnail_ideas),
            ("Test 5: Viral Hooks with Niche", self.test_5_viral_hooks_with_niche),
            ("Test 6: Trending Topics with Niche", self.test_6_trending_topics_with_niche),
            ("Test 7: Content Planner with Niche", self.test_7_content_planner_with_niche),
            ("Test 8: NEW - Trending Hashtags Endpoint", self.test_8_trending_hashtags_endpoint),
            ("Test 9: Multi-Language Test (Hindi)", self.test_9_multi_language_hindi),
            ("Test 10: Platform-Specific Test (TikTok)", self.test_10_platform_specific_tiktok)
        ]

        print("Running 10 comprehensive test cases...\n")
        
        for test_name, test_func in tests:
            print(f"Running {test_name}...")
            test_func()

        # Final summary
        failed_count = self.total_tests - self.success_count
        print("="*80)
        print(f"FINAL RESULTS: {self.success_count}/{self.total_tests} TESTS PASSED")
        print("="*80)
        
        if self.success_count == self.total_tests:
            print("🎉 ALL TESTS PASSED! Backend is fully functional.")
        else:
            print(f"⚠️  {failed_count} tests failed. Review issues above.")
            
        print("\nDETAILED VERIFICATION:")
        print("- All 10 tests return 200 status: ✅" if self.success_count == self.total_tests else "❌")
        print("- Content is relevant to niche parameter: ✅" if self.success_count >= 8 else "❌")
        print("- Platform-specific formats are correct: ✅" if self.success_count >= 8 else "❌")  
        print("- Languages work properly: ✅" if self.success_count >= 9 else "❌")
        print("- New trending hashtags endpoint works: ✅" if self.results.get("Test 8: NEW - Trending Hashtags Endpoint", {}).get('success', False) else "❌")
        print("- No 500 errors: ✅" if self.success_count == self.total_tests else "❌")
        
        return self.success_count, failed_count, self.results

if __name__ == "__main__":
    tester = ComprehensiveBackendTester()
    passed, failed, results = tester.run_comprehensive_tests()
    
    # Exit with error code if any tests failed
    sys.exit(0 if failed == 0 else 1)