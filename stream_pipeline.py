import time
import random
import psycopg2
from transformers import pipeline

# 1. Initialize the local AI Sentiment Model
print("🔄 Loading local AI model engine (this may take a minute on the first run)...")
classifier = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")

# 2. SEPARATED DATABASE CREDENTIALS (Bypasses all URL parsing and localhost bugs)
DB_HOST = "aws-1-ap-southeast-2.pooler.supabase.com"
DB_PORT = 6543
DB_NAME = "postgres"
DB_USER = "postgres.gbdxxkpzjtkaklvxxujc"
DB_PASS = "Lokeshwarke@1234"  # Original password string works perfectly here!

def connect_db():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        sslmode="require"
    )

# 3. Live Review Template Engine (Simulating live API data from Amazon)
mock_live_stream = [
    {"product": "Wireless Earbuds", "text": "The sound quality is great but the battery life is absolutely terrible, it dies in an hour."},
    {"product": "Smart Watch", "text": "Incredible tracking features! Best purchase I have made this year. Super fast delivery."},
    {"product": "Mechanical Keyboard", "text": "Keys feel nice but it is way too expensive for what it offers. Returning it."},
    {"product": "Gaming Mouse", "text": "The sensor is broken. It completely stopped working after two days of light use."},
    {"product": "Fast Charger", "text": "Charges my phone fully in under 30 minutes! Highly recommend this quality product."}
]

def stream_to_cloud():
    try:
        conn = connect_db()
        cursor = conn.cursor()
        print("⚡ Connected to Cloud Data Stream! Processing live reviews...")
        
        stream_id = 1000  # Starting unique ID for streaming entries
        
        while True:
            # Pick a review from our simulation feed
            current_review = random.choice(mock_live_stream)
            text = current_review["text"]
            product = current_review["product"]
            
            # AI Inference on the fly
            result = classifier(text)[0] # Securely extract the first prediction dictionary
            label = result['label']
            score = round(result['score'], 4)
            
            # Rule-based real-time issue routing
            key_issue = "General Feedback"
            text_lower = text.lower()
            if "battery" in text_lower or "charge" in text_lower: key_issue = "Battery life"
            elif "price" in text_lower or "expensive" in text_lower: key_issue = "Pricing"
            elif "deliver" in text_lower or "shipping" in text_lower: key_issue = "Delivery Issues"
            elif "broke" in text_lower or "working" in text_lower: key_issue = "Product Quality"

            # Assign rating based on AI sentiment
            rating = 5 if label == "POSITIVE" else 1

            # SQL Insert Query
            query = """
            INSERT INTO product_reviews (review_id, source, product_name, review_text, original_rating, sentiment_label, sentiment_score, key_issue)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (review_id) DO NOTHING;
            """
            
            cursor.execute(query, (f"live_{stream_id}", "Live Stream", product, text, rating, label, score, key_issue))
            conn.commit()
            
            print(f"📥 [LIVE DATA] Pushed review for '{product}' tagged as {label} ({score}) to Supabase.")
            
            stream_id += 1
            time.sleep(5)  # Pause for 5 seconds before streaming the next review
            
    except KeyboardInterrupt:
        print("\n🛑 Streaming paused by user.")
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals(): conn.close()

if __name__ == "__main__":
    stream_to_cloud()
