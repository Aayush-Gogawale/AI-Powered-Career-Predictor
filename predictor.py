import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
import pickle, os

# --- Load Dataset ---
df = pd.read_excel("career_data.xlsx")

# Combine all text columns
df['combined'] = df['Interest'] + " " + df['Skills'] + " " + df['Aptitude']

X = df['combined']
y = df['Career']

# --- Split Data ---
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# --- TF-IDF + Logistic Regression Pipeline ---
model_pipeline = Pipeline([
    ('tfidf', TfidfVectorizer()),
    ('lr', LogisticRegression(max_iter=1000))
])

# --- Train the Model ---
model_pipeline.fit(X_train, y_train)
accuracy = model_pipeline.score(X_test, y_test)
print("✅ Model Trained Successfully!")
print(f"📊 Logistic Regression Accuracy: {round(accuracy * 100, 2)}%")

# --- Save Model ---
os.makedirs("model", exist_ok=True)
with open("model/career_predictor.pkl", "wb") as f:
    pickle.dump(model_pipeline, f)

# --- Prediction Function ---
def predict_career(user_input):
    with open("model/career_predictor.pkl", "rb") as f:
        model = pickle.load(f)
    return model.predict([user_input])[0]
