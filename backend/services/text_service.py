"""
Path: c:/Users/Saravanan/Downloads/PsyNexus/backend/services/text_service.py
Purpose: Analyzes the sentiment of the transcribed spoken text using HuggingFace Transformers.
Detects Positive, Negative, and Neutral sentiments and returns their confidence scores.
"""
from transformers import pipeline
import warnings

# Suppress typical huggingface warnings for cleaner console output
warnings.filterwarnings("ignore")

# Load the model globally so it's ready in memory for API requests.
# We use 'cardiffnlp/twitter-roberta-base-sentiment' because it natively supports 3 classes:
# LABEL_0: Negative, LABEL_1: Neutral, LABEL_2: Positive.
print("Loading HuggingFace Text Sentiment model... This may take a moment.")
sentiment_pipeline = pipeline(
    "sentiment-analysis", 
    model="cardiffnlp/twitter-roberta-base-sentiment", 
    top_k=None # top_k=None forces the pipeline to return confidence scores for ALL 3 classes
)

def analyze_text_sentiment(text):
    """
    Analyzes the sentiment of the given text and extracts confidence scores.
    
    Args:
        text (str): The transcript text to analyze.
        
    Returns:
        dict: A dictionary containing the predominant sentiment and all 3 confidence scores.
    """
    if not text or not text.strip():
        return {
            "status": False,
            "error": "No text provided for analysis"
        }
        
    try:
        # Run inference
        results = sentiment_pipeline(text)
        
        # When top_k=None, results is a list of lists containing dicts.
        # Example format: [[{'label': 'LABEL_0', 'score': 0.01}, ...]]
        scores_data = results[0] if isinstance(results[0], list) else results
        
        # Map raw model labels to human-readable sentiments
        label_mapping = {
            "LABEL_0": "Negative",
            "LABEL_1": "Neutral",
            "LABEL_2": "Positive"
        }
        
        confidence_scores = {}
        highest_score = -1
        predominant_sentiment = "Neutral"
        
        # Extract and format scores
        for item in scores_data:
            sentiment_name = label_mapping.get(item['label'], "Unknown")
            score = float(item['score'])
            confidence_scores[sentiment_name] = score
            
            # Determine the dominant emotion
            if score > highest_score:
                highest_score = score
                predominant_sentiment = sentiment_name
                
        return {
            "status": True,
            "predominant_sentiment": predominant_sentiment,
            "confidence_scores": confidence_scores
        }
        
    except Exception as e:
        return {
            "status": False,
            "error": f"Text sentiment analysis failed: {str(e)}"
        }
