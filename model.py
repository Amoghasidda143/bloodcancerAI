import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib

data = pd.read_csv("cbc_data.csv")

X = data[['WBC','RBC','Hemoglobin','Platelets','MCV','Age']]
y = data['Risk']

X_train, X_test, y_train, y_test = train_test_split(X,y,test_size=0.2, random_state=42)

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train,y_train)

y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print(f"Model Accuracy: {accuracy:.2f}")
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

joblib.dump(model,"model.pkl")

print(f"\nModel trained and saved as 'model.pkl'")
print(f"Feature importance: {dict(zip(X.columns, model.feature_importances_))}")