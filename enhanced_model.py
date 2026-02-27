import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib
from trend_detection import TrendDetector

class EnhancedRiskPredictor:
    def __init__(self):
        self.base_model = None
        self.trend_detector = TrendDetector()
        self.risk_mapping = {'Low': 0, 'Medium': 1, 'High': 2}
        self.reverse_risk_mapping = {0: 'Low', 1: 'Medium', 2: 'High'}
    
    def train_base_model(self, data_path: str = 'cbc_data.csv'):
        """Train the base Random Forest model"""
        data = pd.read_csv(data_path)
        
        X = data[['WBC','RBC','Hemoglobin','Platelets','MCV','Age']]
        y = data['Risk']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        self.base_model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.base_model.fit(X_train, y_train)
        
        # Evaluate base model
        y_pred = self.base_model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"Base Model Accuracy: {accuracy:.2f}")
        print(f"Feature importance: {dict(zip(X.columns, self.base_model.feature_importances_))}")
        
        return accuracy
    
    def predict_with_trends(self, current_data: pd.DataFrame, patient_history: pd.DataFrame = None) -> dict:
        """
        Predict risk with trend adjustment
        
        Args:
            current_data: DataFrame with current CBC values (single row)
            patient_history: DataFrame with historical patient data
        
        Returns:
            Dictionary with base prediction, trend analysis, and adjusted prediction
        """
        if self.base_model is None:
            raise ValueError("Model not trained. Call train_base_model() first.")
        
        # Extract only the features needed for prediction
        feature_columns = ['WBC','RBC','Hemoglobin','Platelets','MCV','Age']
        prediction_data = current_data[feature_columns]
        
        # Base prediction
        base_prediction = self.base_model.predict(prediction_data)[0]
        base_probabilities = self.base_model.predict_proba(prediction_data)[0]
        
        result = {
            'patient_id': current_data['PatientID'].iloc[0] if 'PatientID' in current_data.columns else 'Unknown',
            'timestamp': current_data['Timestamp'].iloc[0] if 'Timestamp' in current_data.columns else 'Unknown',
            'base_prediction': base_prediction,
            'base_probabilities': dict(zip(self.base_model.classes_, base_probabilities)),
            'trend_analysis': None,
            'adjusted_prediction': base_prediction,
            'adjusted_probabilities': dict(zip(self.base_model.classes_, base_probabilities)),
            'risk_increase': 0
        }
        
        # Apply trend adjustment if patient history is available
        if patient_history is not None and len(patient_history) > 1:
            trend_analysis = self.trend_detector.calculate_trend_score(patient_history)
            result['trend_analysis'] = trend_analysis
            
            if trend_analysis['has_concerning_trends']:
                # Adjust probabilities based on trend
                adjusted_probs = self._adjust_probabilities(
                    base_probabilities, 
                    trend_analysis['risk_adjustment']
                )
                
                # Get new prediction
                adjusted_pred_idx = np.argmax(adjusted_probs)
                adjusted_prediction = self.reverse_risk_mapping[adjusted_pred_idx]
                
                result['adjusted_prediction'] = adjusted_prediction
                result['adjusted_probabilities'] = dict(zip(self.base_model.classes_, adjusted_probs))
                result['risk_increase'] = trend_analysis['risk_adjustment']
        
        return result
    
    def _adjust_probabilities(self, base_probs: np.array, risk_adjustment: float) -> np.array:
        """Adjust probabilities based on trend risk adjustment"""
        adjusted_probs = base_probs.copy()
        
        # Shift probability mass towards higher risk categories
        if risk_adjustment > 0:
            # Reduce Low risk probability
            adjusted_probs[0] *= (1 - risk_adjustment)
            
            # Distribute to Medium and High
            medium_increase = risk_adjustment * 0.4
            high_increase = risk_adjustment * 0.6
            
            adjusted_probs[1] += medium_increase
            adjusted_probs[2] += high_increase
            
            # Normalize to ensure sum = 1
            adjusted_probs = adjusted_probs / np.sum(adjusted_probs)
        
        return adjusted_probs
    
    def save_model(self, path: str = 'enhanced_model.pkl'):
        """Save the enhanced model"""
        joblib.dump(self, path)
        print(f"Enhanced model saved as '{path}'")
    
    @classmethod
    def load_model(cls, path: str = 'enhanced_model.pkl'):
        """Load the enhanced model"""
        return joblib.load(path)

def main():
    # Train and test the enhanced model
    predictor = EnhancedRiskPredictor()
    
    # Train base model
    print("Training base model...")
    predictor.train_base_model()
    
    # Save the enhanced model
    predictor.save_model()
    
    # Test with trend analysis
    print("\n" + "="*60)
    print("Testing with trend analysis...")
    
    # Load patient history
    patient_data = pd.read_csv('cbc_data_with_trends.csv')
    
    # Test for each patient
    for patient_id in ['P001', 'P002', 'P003', 'P004', 'P005', 'P006']:
        history = patient_data[patient_data['PatientID'] == patient_id]
        current = history.iloc[[-1]]  # Most recent record
        
        result = predictor.predict_with_trends(current, history)
        
        print(f"\nPatient {patient_id}:")
        print(f"  Base Prediction: {result['base_prediction']}")
        print(f"  Base Probabilities: {result['base_probabilities']}")
        
        if result['trend_analysis']:
            print(f"  Trend Score: {result['trend_analysis']['trend_score']:.3f}")
            print(f"  Risk Adjustment: +{result['trend_analysis']['risk_adjustment']:.1%}")
            print(f"  Trend Summary: {predictor.trend_detector.get_trend_summary(result['trend_analysis'])}")
        
        print(f"  Adjusted Prediction: {result['adjusted_prediction']}")
        print(f"  Adjusted Probabilities: {result['adjusted_probabilities']}")
        
        if result['adjusted_prediction'] != result['base_prediction']:
            print(f"  WARNING: Risk level increased due to trends!")

if __name__ == "__main__":
    main()
