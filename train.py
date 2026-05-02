import joblib
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
import os

def train_and_save_model(model_path="model.joblib"):
    print("Loading Iris dataset...")
    iris = load_iris()
    X, y = iris.data, iris.target

    print("Training Logistic Regression model...")
    model = LogisticRegression(max_iter=200)
    model.fit(X, y)

    print(f"Saving model to {model_path}...")
    joblib.dump(model, model_path)
    print("Model training and saving complete.")

if __name__ == "__main__":
    train_and_save_model()
