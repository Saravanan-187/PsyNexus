# PsyNexus Security, Privacy, and Data-Governance Audit

## A. Security Controls Currently Implemented
The following controls have been verified as actively implemented within the PsyNexus codebase:
- **JWT Authentication**: Secure token issuance using PyJWT with HS256 signatures and 24-hour expiration (`auth.py`).
- **Password Hashing**: Industry-standard bcrypt with automated salting is applied to all user passwords prior to database storage.
- **Ephemeral Biometric Storage**: Audio files and facial captures are temporarily written to the local filesystem (`uploads/`) for analysis and are explicitly deleted in the `finally` block of the request lifecycle (`chat.py`).
- **Local AI Inference**: Whisper (speech-to-text) and DeepFace (emotion recognition) run entirely on the local backend server, ensuring raw biometric data (audio/images) is never transmitted to third-party external APIs.
- **Path Traversal Protection**: Uploaded files are securely renamed using UUIDs, discarding user-provided filenames to prevent directory traversal attacks.
- **NoSQL Injection Defense**: MongoDB queries utilize PyMongo's dictionary-based query construction, preventing string-concatenation injection attacks.
- **Basic Data Isolation**: Assessment history retrieval queries strictly filter by the authenticated user's ID.

## B. Security and Privacy Considerations Requiring Further Development
As an actively developing research prototype, PsyNexus has several areas where additional protection is planned for future enhancement:
- **API Rate Limiting & Brute Force Protection**: Currently under development, authentication endpoints require throttling to protect against credential stuffing attacks.
- **Granular Authorization (IDOR Prevention)**: While history is filtered, specific endpoints (such as report generation) require further strengthening to ensure users can only act upon `assessment_ids` they explicitly own.
- **Data Deletion Mechanisms**: To align with privacy frameworks (e.g., GDPR Right to Erasure), explicit endpoints for account and assessment deletion are planned for a future release.
- **File Upload Hardening**: Additional protection is planned for upload endpoints to enforce strict MIME-type validation and maximum file size constraints (`MAX_CONTENT_LENGTH`) to prevent Denial of Service.
- **Third-Party Data Flow Minimization**: While biometric data is processed locally, transcribed text and conversation history are transmitted to OpenRouter. Future enhancements will explore local LLM deployment (e.g., Llama-cpp) to achieve a fully air-gapped mental wellness architecture.
- **Production Configuration**: The application currently runs with Flask debug mode enabled and overly permissive CORS headers (`*`), which will be restricted in the production deployment pipeline.

## Privacy Data Flow Diagram
```text
User
 ↓ (HTTPS - Client Side)
React Frontend
 ↓ (Audio Blob, Image Blob, Text History)
Backend (Flask)
 ├── Image  ---> DeepFace (Local inference, image deleted)
 ├── Audio  ---> Whisper (Local inference, audio deleted)
 ├── Text   ---> OpenRouter API (External HTTPS, sends transcript/history)
 ├── Fusion ---> Local logic
 └── Risk Scores & Hashed Credentials ---> MongoDB Atlas (External HTTPS storage)
```
