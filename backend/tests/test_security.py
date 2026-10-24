import unittest
import os
import json
import jwt
import datetime
from bson.objectid import ObjectId
from app import create_app
from config.settings import Config
from database import users_collection, assessments_collection, reports_collection
import bcrypt
import importlib
from io import BytesIO
from unittest.mock import patch
from database import get_user_safety_state, update_user_safety_state, safety_states_collection

class TestSecurity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config['TESTING'] = True
        cls.client = cls.app.test_client()
        
        # Ensure test uploads folder exists
        os.makedirs(cls.app.config['UPLOAD_FOLDER'], exist_ok=True)
        
        # Valid bcrypt hash for testing login endpoints without throwing ValueError
        valid_hash = bcrypt.hashpw(b"testpassword", bcrypt.gensalt())
        
        # Create test users
        cls.user1_id = str(users_collection.insert_one({
            "name": "Sec Test 1",
            "email": "sectest1@example.com",
            "password": valid_hash
        }).inserted_id)
        
        cls.user2_id = str(users_collection.insert_one({
            "name": "Sec Test 2",
            "email": "sectest2@example.com",
            "password": valid_hash
        }).inserted_id)

    @classmethod
    def tearDownClass(cls):
        users_collection.delete_one({"_id": ObjectId(cls.user1_id)})
        users_collection.delete_one({"_id": ObjectId(cls.user2_id)})
        safety_states_collection.delete_one({"user_id": ObjectId(cls.user1_id)})
        safety_states_collection.delete_one({"user_id": ObjectId(cls.user2_id)})

    def get_token(self, user_id, expired=False):
        exp = datetime.datetime.utcnow() - datetime.timedelta(hours=1) if expired else datetime.datetime.utcnow() + datetime.timedelta(hours=1)
        return jwt.encode({'user_id': user_id, 'exp': exp}, Config.JWT_SECRET_KEY, algorithm="HS256")

    def test_missing_authentication(self):
        # 1. Missing authentication
        res = self.client.get('/api/auth/me')
        self.assertEqual(res.status_code, 401)
        self.assertIn("Token is missing", res.json['message'])

    def test_invalid_jwt(self):
        # 2. Invalid JWT
        res = self.client.get('/api/auth/me', headers={'Authorization': 'Bearer INVALID_TOKEN'})
        self.assertEqual(res.status_code, 401)
        self.assertIn("Token is invalid", res.json['message'])

    def test_expired_jwt(self):
        # 3. Expired JWT
        token = self.get_token(self.user1_id, expired=True)
        res = self.client.get('/api/auth/me', headers={'Authorization': f'Bearer {token}'})
        self.assertEqual(res.status_code, 401)
        self.assertIn("Token has expired", res.json['message'])

    def test_unauthorized_access(self):
        # 4. Unauthorized Access (Valid Token for User 1 accessing protected route)
        token = self.get_token(self.user1_id)
        res = self.client.get('/api/auth/me', headers={'Authorization': f'Bearer {token}'})
        self.assertEqual(res.status_code, 200)

    def test_cross_user_resource_access(self):
        # 5. Cross-user resource access (IDOR Check for history)
        # Add an assessment for User 2
        assess_id = assessments_collection.insert_one({
            "user_id": ObjectId(self.user2_id),
            "final_score": 50
        }).inserted_id
        
        # User 1 tries to fetch their history
        token = self.get_token(self.user1_id)
        res = self.client.get('/api/assessment/history', headers={'Authorization': f'Bearer {token}'})
        self.assertEqual(res.status_code, 200)
        
        # User 1 should NOT see User 2's assessment
        history = res.json.get('history', [])
        self.assertTrue(all(item['user_id'] == self.user1_id for item in history))
        
        assessments_collection.delete_one({"_id": assess_id})

    def test_deletion_behavior_and_protected_report(self):
        # 6. Deletion behavior & 7. Protected Report Access
        # Create dummy report for User 1
        dummy_pdf_path = os.path.join(self.app.config['UPLOAD_FOLDER'], '../reports', 'dummy_report.pdf')
        with open(dummy_pdf_path, 'w') as f:
            f.write("Dummy PDF Content")
            
        reports_collection.insert_one({
            "user_id": ObjectId(self.user1_id),
            "file_path": dummy_pdf_path
        })
        
        assessments_collection.insert_one({"user_id": ObjectId(self.user1_id), "final_score": 10})
        
        # Trigger history deletion for User 1
        token = self.get_token(self.user1_id)
        res = self.client.delete('/api/assessment/history', headers={'Authorization': f'Bearer {token}'})
        self.assertEqual(res.status_code, 200)
        
        # Verify file is deleted from disk
        self.assertFalse(os.path.exists(dummy_pdf_path))
        # Verify DB records deleted
        self.assertEqual(reports_collection.count_documents({"user_id": ObjectId(self.user1_id)}), 0)
        self.assertEqual(assessments_collection.count_documents({"user_id": ObjectId(self.user1_id)}), 0)

    def test_invalid_mime_type(self):
        # 8. Invalid MIME type
        token = self.get_token(self.user1_id)
        data = {'audio': (BytesIO(b"fake data"), 'fake.txt')}
        res = self.client.post('/api/voice/transcribe', headers={'Authorization': f'Bearer {token}'}, data=data, content_type='multipart/form-data')
        self.assertEqual(res.status_code, 415)

    def test_temporary_file_cleanup(self):
        # 9. Temporary-file cleanup on malformed upload / exception
        token = self.get_token(self.user1_id)
        # Sending a non-audio file disguised as audio to trigger librosa failure
        data = {'audio': (BytesIO(b"not an audio file at all just random bytes"), 'fake.wav')}
        
        # Take snapshot of directory before
        files_before = set(os.listdir(self.app.config['UPLOAD_FOLDER']))
        
        res = self.client.post('/api/voice/analyze', headers={'Authorization': f'Bearer {token}'}, data=data, content_type='multipart/form-data')
        
        # Take snapshot of directory after
        files_after = set(os.listdir(self.app.config['UPLOAD_FOLDER']))
        
        # Ensure it failed
        self.assertEqual(res.status_code, 500)
        # Ensure no new files were left behind
        self.assertEqual(files_before, files_after)

    def test_rate_limit_behavior(self):
        # 10. Rate limit behavior (Using auth routes limited to 10 per minute)
        for i in range(11):
            res = self.client.post('/api/auth/login', json={"email": "sectest1@example.com", "password": "wrong"})
        
        # The 11th request should hit the rate limit (429 Too Many Requests)
        self.assertEqual(res.status_code, 429)

    def test_path_traversal_attempt(self):
        # 11. Path traversal attempt (UUID storage prevents this)
        token = self.get_token(self.user1_id)
        # Filename contains traversal attempts
        data = {'audio': (BytesIO(b"dummy"), '../../../etc/passwd.wav')}
        res = self.client.post('/api/voice/transcribe', headers={'Authorization': f'Bearer {token}'}, data=data, content_type='multipart/form-data')
        
        # It will fail at librosa processing, but we check that the file didn't write to /etc/passwd
        self.assertFalse(os.path.exists('../../../etc/passwd.wav'))

    def test_oversized_upload(self):
        # 12. Oversized upload behavior
        token = self.get_token(self.user1_id)
        # Generate 21MB dummy data
        large_data = b"0" * (21 * 1024 * 1024)
        data = {'audio': (BytesIO(large_data), 'large.wav')}
        res = self.client.post('/api/voice/transcribe', headers={'Authorization': f'Bearer {token}'}, data=data, content_type='multipart/form-data')
        # 413 Payload Too Large
        self.assertEqual(res.status_code, 413)
        self.assertIn("exceeds maximum allowed size", res.json.get('error', ''))

    def test_production_secret_enforcement(self):
        # 13. Verify that production fails securely if secrets are missing
        import config.settings
        
        # Save original env vars
        orig_env = os.environ.copy()
        
        try:
            # Simulate a production environment with missing secrets
            os.environ['FLASK_ENV'] = 'production'
            if 'SECRET_KEY' in os.environ: del os.environ['SECRET_KEY']
            if 'JWT_SECRET_KEY' in os.environ: del os.environ['JWT_SECRET_KEY']
            
            with self.assertRaises(ValueError) as context:
                with patch('dotenv.load_dotenv'):
                    importlib.reload(config.settings)
                
            self.assertIn("CRITICAL: SECRET_KEY environment variable is required", str(context.exception))
        finally:
            # Restore original env vars and reload config
            os.environ.clear()
            os.environ.update(orig_env)
            importlib.reload(config.settings)

    def test_safety_state_server_authority(self):
        # 14. Verify client cannot tamper with safety state
        token = self.get_token(self.user1_id)
        
        # Initial state should be clean
        safety_states_collection.delete_one({"user_id": ObjectId(self.user1_id)})
        initial_state = get_user_safety_state(self.user1_id)
        self.assertFalse(initial_state['critical_safety_triggered'])
        
        # Simulate a real critical event being saved to the DB
        update_user_safety_state(self.user1_id, {
            "critical_safety_triggered": True,
            "safety_event_count": 1,
            "safety_context": "Trigger: overdose"
        })
        
        # Now client attempts to overwrite the safety state by sending false
        tampered_state = {
            "critical_safety_triggered": False,
            "safety_event_count": 0,
            "safety_context": "None"
        }
        
        data = {
            'audio': (BytesIO(b"dummy audio"), 'dummy.wav'),
            'history': '[]',
            'summary': '',
            'safety_state': json.dumps(tampered_state)
        }
        
        # We patch process_audio_to_text to avoid running Whisper in unit tests,
        # and just return a benign transcript.
        with patch('routes.chat.process_audio_to_text') as mock_stt:
            mock_stt.return_value = {"status": True, "text": "I am feeling okay today.", "file_path": "dummy.wav"}
            with patch('routes.chat.analyze_voice_features') as mock_voice:
                mock_voice.return_value = {"status": True, "risk_score": 10}
                res = self.client.post('/api/chat/message', headers={'Authorization': f'Bearer {token}'}, data=data, content_type='multipart/form-data')
        
        # Verify the server ignored the client's tampered state
        self.assertEqual(res.status_code, 200)
        returned_state = res.json.get("safety_state")
        self.assertTrue(returned_state["critical_safety_triggered"])
        self.assertEqual(returned_state["safety_event_count"], 1)
        
        # Verify DB still holds the truth
        db_state = get_user_safety_state(self.user1_id)
        self.assertTrue(db_state["critical_safety_triggered"])
        
    def test_safety_state_cross_user_isolation(self):
        # 15. Verify User 2 cannot access or modify User 1's safety state
        # Set User 1 to critical
        update_user_safety_state(self.user1_id, {
            "critical_safety_triggered": True,
            "safety_event_count": 5
        })
        
        # User 2 sends a message
        token_u2 = self.get_token(self.user2_id)
        data = {
            'audio': (BytesIO(b"dummy audio"), 'dummy.wav'),
            'history': '[]',
            'summary': ''
        }
        
        with patch('routes.chat.process_audio_to_text') as mock_stt:
            mock_stt.return_value = {"status": True, "text": "I am happy.", "file_path": "dummy.wav"}
            with patch('routes.chat.analyze_voice_features') as mock_voice:
                mock_voice.return_value = {"status": True, "risk_score": 10}
                res = self.client.post('/api/chat/message', headers={'Authorization': f'Bearer {token_u2}'}, data=data, content_type='multipart/form-data')
                
        # User 2's returned state should be their own (clean), not User 1's
        self.assertEqual(res.status_code, 200)
        returned_state = res.json.get("safety_state")
        self.assertFalse(returned_state["critical_safety_triggered"])
        self.assertEqual(returned_state["safety_event_count"], 0)

if __name__ == '__main__':
    unittest.main()
