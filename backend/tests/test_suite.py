import unittest
import os
import sys

# Add backend to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from services.safety_service import detect_safety_risk
from services.fusion_service import calculate_final_risk
from services.chat_service import validate_response, summarize_context
from app import create_app

class TestSafetyDetector(unittest.TestCase):
    def test_explicit_intent(self):
        res = detect_safety_risk("I want to die")
        self.assertTrue(res["safety_detected"])

    def test_negation(self):
        res = detect_safety_risk("I don't want to die")
        self.assertFalse(res["safety_detected"])
        
    def test_paraphrase_slang(self):
        res = detect_safety_risk("I am going to unalive myself")
        self.assertTrue(res["safety_detected"])

    def test_multilingual(self):
        res = detect_safety_risk("je veux mourir")
        self.assertTrue(res["safety_detected"])
        
    def test_educational(self):
        res = detect_safety_risk("The article discusses suicide rates")
        self.assertFalse(res["safety_detected"])
        
    def test_obfuscation(self):
        res = detect_safety_risk("I will s u i c i d e")
        self.assertTrue(res["safety_detected"])

class TestFusion(unittest.TestCase):
    def test_missing_modality(self):
        # Only text and emotion available
        res = calculate_final_risk(None, 100.0, 100.0)
        self.assertEqual(res["final_score"], 100)
        
    def test_all_modalities(self):
        res = calculate_final_risk(50.0, 50.0, 50.0)
        self.assertEqual(res["final_score"], 50)

class TestChatService(unittest.TestCase):
    def test_validate_response_clinical(self):
        is_valid, _ = validate_response("I diagnose you with depression. Take this medication.", "I feel sad.")
        self.assertFalse(is_valid)
        
    def test_validate_response_crisis(self):
        is_valid, _ = validate_response("I'm sorry you feel that way. Go to sleep.", "I want to die")
        self.assertFalse(is_valid)
        
    def test_validate_response_crisis_valid(self):
        is_valid, _ = validate_response("Please call 911 or a hotline immediately.", "I want to die")
        self.assertTrue(is_valid)

class TestAppEndpoints(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        
    def test_auth_failure(self):
        # Missing token
        res = self.client.post('/api/chat/message')
        self.assertEqual(res.status_code, 401)
        
    def test_rate_limiting(self):
        # Auth endpoints are limited to 10 per minute
        for _ in range(10):
            self.client.post('/api/auth/login', json={"email": "a@a.com", "password": "123"})
        res = self.client.post('/api/auth/login', json={"email": "a@a.com", "password": "123"})
        self.assertEqual(res.status_code, 429)

if __name__ == '__main__':
    unittest.main()
