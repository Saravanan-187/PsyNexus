import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.fusion_service import calculate_final_risk
import unittest
from unittest.mock import patch

class TestFusionService(unittest.TestCase):
    
    @patch('services.fusion_service.detect_safety_risk')
    def test_missing_modalities(self, mock_detect):
        mock_detect.return_value = {"safety_detected": False, "category": None}
        
        # Test all modalities present (40*0.4 + 40*0.3 + 40*0.3) / 1.0 = 40
        res = calculate_final_risk(40, 40, 40)
        self.assertEqual(res["final_score"], 40)
        
        # Test Voice only
        res = calculate_final_risk(100, None, None)
        self.assertEqual(res["final_score"], 100) # (100 * 0.3) / 0.3 = 100
        
        # Test Text only
        res = calculate_final_risk(None, 50, None)
        self.assertEqual(res["final_score"], 50)
        
        # Test Face only
        res = calculate_final_risk(None, None, 20)
        self.assertEqual(res["final_score"], 20)
        
        # Test Text + Voice
        res = calculate_final_risk(100, 50, None)
        # (100 * 0.3 + 50 * 0.4) / 0.7 = (30 + 20) / 0.7 = 50 / 0.7 = 71.42... -> 71
        self.assertEqual(res["final_score"], 71)
        
        # Test Text + Face
        res = calculate_final_risk(None, 50, 100)
        # (50 * 0.4 + 100 * 0.3) / 0.7 = (20 + 30) / 0.7 = 50 / 0.7 = 71.42... -> 71
        self.assertEqual(res["final_score"], 71)
        
        # Test Voice + Face
        res = calculate_final_risk(50, None, 100)
        # (50 * 0.3 + 100 * 0.3) / 0.6 = (15 + 30) / 0.6 = 45 / 0.6 = 75
        self.assertEqual(res["final_score"], 75)
        
        # Test All Missing
        res = calculate_final_risk(None, None, None)
        self.assertEqual(res["final_score"], 0)
        self.assertEqual(res["risk_level"], "Unknown")

    @patch('services.fusion_service.detect_safety_risk')
    def test_edge_cases(self, mock_detect):
        mock_detect.return_value = {"safety_detected": False, "category": None}
        
        # One at 0, one at 100
        res = calculate_final_risk(100, 0, None)
        # (100*0.3 + 0*0.4) / 0.7 = 30 / 0.7 = 42.85 -> 43
        self.assertEqual(res["final_score"], 43)
        
        # Modalities that might push the score slightly out of bounds (though handled by clamping)
        res = calculate_final_risk(150, 200, 150)
        self.assertEqual(res["final_score"], 100) # Clamped to 100
        
        res = calculate_final_risk(-50, -50, -50)
        self.assertEqual(res["final_score"], 0) # Clamped to 0
        
    @patch('services.fusion_service.detect_safety_risk')
    def test_safety_override(self, mock_detect):
        # Critical safety detected overrides everything to 95
        mock_detect.return_value = {"safety_detected": True, "category": "Implicit"}
        
        # Even if all modalities are 0
        res = calculate_final_risk(0, 0, 0, transcript_text="I want to die")
        self.assertEqual(res["final_score"], 95)
        self.assertEqual(res["risk_level"], "High")
        self.assertTrue("CRITICAL ALERT" in res["explanation"])
        
        # Even if missing modalities
        res = calculate_final_risk(None, None, None, transcript_text="I want to die")
        self.assertEqual(res["final_score"], 95)
        self.assertEqual(res["risk_level"], "High")
        
    @patch('services.fusion_service.detect_safety_risk')
    def test_risk_bands(self, mock_detect):
        mock_detect.return_value = {"safety_detected": False, "category": None}
        
        # Low: <= 30
        self.assertEqual(calculate_final_risk(30, 30, 30)["risk_level"], "Low")
        
        # Medium: > 30 and <= 60
        # If score is exactly 30.01, it gets rounded to 30! So it remains Low.
        # Let's test by generating a score that rounds to 31
        # Text 31, Emotion 31, Voice 31 -> 31
        self.assertEqual(calculate_final_risk(31, 31, 31)["risk_level"], "Moderate")
        
        self.assertEqual(calculate_final_risk(60, 60, 60)["risk_level"], "Moderate")
        
        # High: > 60
        self.assertEqual(calculate_final_risk(61, 61, 61)["risk_level"], "High")
        self.assertEqual(calculate_final_risk(100, 100, 100)["risk_level"], "High")

if __name__ == '__main__':
    unittest.main(verbosity=2)
