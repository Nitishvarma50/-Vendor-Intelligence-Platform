import pandas as pd
from textblob import TextBlob
import logging
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import NMF

logger = logging.getLogger("NLPEngine")

def analyze_vendor_feedback(feedback_dict):
    """
    Perform Sentiment Analysis and Topic Modeling (NMF) on vendor comments.
    feedback_dict: { vendor_name: [list of comments] }
    """
    logger.info("Starting Hybrid NLP analysis (Sentiment + Topic Modeling)...")
    
    vendor_insights = {}
    all_comments = []
    
    for vendor, comments in feedback_dict.items():
        combined_text = " ".join(comments)
        sentiment = TextBlob(combined_text).sentiment
        
        vendor_insights[vendor] = {
            "sentiment_score": round(sentiment.polarity, 2),
            "subjectivity": round(sentiment.subjectivity, 2),
            "sentiment_label": "Positive" if sentiment.polarity > 0.1 else ("Negative" if sentiment.polarity < -0.1 else "Neutral")
        }
        all_comments.extend(comments)

    # Global Topic Modeling (Complaint Themes)
    global_themes = []
    if len(all_comments) > 5:
        try:
            vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
            X = vectorizer.fit_transform(all_comments)
            nmf = NMF(n_components=3, random_state=42)
            nmf.fit(X)
            
            feature_names = vectorizer.get_feature_names_out()
            for topic_idx, topic in enumerate(nmf.components_):
                top_words = [feature_names[i] for i in topic.argsort()[:-6:-1]]
                global_themes.append({
                    "id": topic_idx,
                    "theme": top_words[0].capitalize(),
                    "keywords": top_words
                })
        except Exception as e:
            logger.warning(f"Topic modeling failed: {e}")

    return {
        "vendor_nlp": vendor_insights,
        "global_themes": global_themes
    }

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    test_data = {"SoftSolutions": ["Late delivery issues", "Good support"], "CloudOps": ["Fast but expensive"]}
    print(analyze_vendor_feedback(test_data))
