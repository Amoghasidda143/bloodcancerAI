import joblib
import pandas as pd

# Load the trained model
model = joblib.load('model.pkl')

# Test with sample data
test_data = {
    'WBC': [5.2, 12.5, 8.1],
    'RBC': [4.9, 3.7, 4.4],
    'Hemoglobin': [14.8, 10.8, 13.2],
    'Platelets': [290, 140, 210],
    'MCV': [91, 80, 87],
    'Age': [32, 48, 39]
}

test_df = pd.DataFrame(test_data)

# Make predictions
predictions = model.predict(test_df)
probabilities = model.predict_proba(test_df)

print("Test Results:")
print("=" * 50)
for i, (pred, probs) in enumerate(zip(predictions, probabilities)):
    print(f"Sample {i+1}:")
    print(f"  Features: {test_df.iloc[i].to_dict()}")
    print(f"  Predicted Risk: {pred}")
    print(f"  Probabilities: {dict(zip(model.classes_, probs))}")
    print()
