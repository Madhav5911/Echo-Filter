import pandas as pd
import pickle
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

# 1. Load your Kaggle dataset (Adjust filename/columns based on your downloaded file)
# Expected format: a CSV with 'review_text' and 'label' (1 = Fake, 0 = Real)
print("Loading dataset...")
df = pd.read_csv("kaggle_reviews.csv") 

# Drop missing values
df.dropna(subset=['review_text', 'label'], inplace=True)

X = df['review_text']
y = df['label']

# 2. Split into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_split=0.2, random_state=42)

# 3. Feature Extraction: Convert text to numerical vectors
vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)

# 4. Train the AI Model
print("Training the ML model...")
model = LogisticRegression()
model.fit(X_train_tfidf, y_train)

# 5. Evaluate performance
predictions = model.predict(X_test_tfidf)
print(f"Model Accuracy: {accuracy_score(y_test, predictions) * 100:.2f}%")
print("\nClassification Report:\n", classification_report(y_test, predictions))

# 6. Save the trained model and vectorizer for deployment
with open("review_classifier.pkl", "wb") as model_file:
    pickle.dump(model, model_file)

with open("tfidf_vectorizer.pkl", "wb") as vec_file:
    pickle.dump(vectorizer, vec_file)

print("Model and Vectorizer saved successfully!")