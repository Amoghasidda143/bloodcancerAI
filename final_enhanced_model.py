import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib
from trend_detection import TrendDetector
from symptom_extractor import SymptomExtractor

class FinalEnhancedRiskPredictor:
    def __init__(self):
        self.base_model = None
        self.trend_detector = TrendDetector()
        self.symptom_extractor = SymptomExtractor()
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
    
    def predict_comprehensive(self, current_data: pd.DataFrame, patient_history: pd.DataFrame = None, 
                             doctor_notes: pd.DataFrame = None) -> dict:
        """
        Comprehensive risk prediction including CBC trends and symptom analysis
        
        Args:
            current_data: DataFrame with current CBC values (single row)
            patient_history: DataFrame with historical patient data
            doctor_notes: DataFrame with doctor notes for the patient
        
        Returns:
            Dictionary with comprehensive risk analysis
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
            'symptom_analysis': None,
            'total_risk_adjustment': 0,
            'final_prediction': base_prediction,
            'final_probabilities': dict(zip(self.base_model.classes_, base_probabilities)),
            'risk_factors': []
        }
        
        # Trend analysis
        trend_adjustment = 0
        if patient_history is not None and len(patient_history) > 1:
            trend_analysis = self.trend_detector.calculate_trend_score(patient_history)
            result['trend_analysis'] = trend_analysis
            
            if trend_analysis['has_concerning_trends']:
                trend_adjustment = trend_analysis['risk_adjustment']
                result['risk_factors'].append(f"Trends: +{trend_adjustment:.1%}")
        
        # Symptom analysis
        symptom_adjustment = 0
        if doctor_notes is not None and len(doctor_notes) > 0:
            # Get most recent note
            most_recent_note = doctor_notes.iloc[-1]['DoctorNote']
            symptom_analysis = self.symptom_extractor.extract_symptoms(most_recent_note)
            result['symptom_analysis'] = symptom_analysis
            
            if symptom_analysis['total_score'] > 0:
                symptom_adjustment = self.symptom_extractor.get_risk_adjustment(symptom_analysis)
                result['risk_factors'].append(f"Symptoms: +{symptom_adjustment:.1%}")
        
        # Calculate total adjustment and final prediction
        total_adjustment = trend_adjustment + symptom_adjustment
        result['total_risk_adjustment'] = total_adjustment
        
        if total_adjustment > 0:
            # Adjust probabilities based on total risk adjustment
            adjusted_probs = self._adjust_probabilities(
                base_probabilities, 
                min(total_adjustment, 0.6)  # Cap at 60% total increase
            )
            
            # Get new prediction
            adjusted_pred_idx = np.argmax(adjusted_probs)
            final_prediction = self.reverse_risk_mapping[adjusted_pred_idx]
            
            result['final_prediction'] = final_prediction
            result['final_probabilities'] = dict(zip(self.base_model.classes_, adjusted_probs))
        
        return result
    
    def _adjust_probabilities(self, base_probs: np.array, risk_adjustment: float) -> np.array:
        """Adjust probabilities based on risk adjustment"""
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
    
    def save_model(self, path: str = 'final_enhanced_model.pkl'):
        """Save the enhanced model"""
        joblib.dump(self, path)
        print(f"Final enhanced model saved as '{path}'")
    
    @classmethod
    def load_model(cls, path: str = 'final_enhanced_model.pkl'):
        """Load the enhanced model"""
        return joblib.load(path)

def main():
    # Train and test the final enhanced model
    predictor = FinalEnhancedRiskPredictor()
    
    # Train base model
    print("Training base model...")
    predictor.train_base_model()
    
    # Save the enhanced model
    predictor.save_model()
    
    # Test with comprehensive analysis
    print("\n" + "="*80)
    print("COMPREHENSIVE RISK PREDICTION TEST")
    print("="*80)
    
    # Load data
    patient_data = pd.read_csv('cbc_data_with_trends.csv')
    doctor_notes = pd.read_csv('doctor_notes.csv')
    
    # Test for each patient
    for patient_id in ['P001', 'P002', 'P003', 'P004', 'P005', 'P006']:
        history = patient_data[patient_data['PatientID'] == patient_id]
        notes = doctor_notes[doctor_notes['PatientID'] == patient_id]
        current = history.iloc[[-1]]  # Most recent record
        
        result = predictor.predict_comprehensive(current, history, notes)
        
        print(f"\n{'-' * 60}")
        print(f"PATIENT {patient_id}")
        print(f"{'-' * 60}")
        print(f"Base Prediction: {result['base_prediction']}")
        print(f"Base Probabilities: {result['base_probabilities']}")
        
        # Trend analysis
        if result['trend_analysis']:
            print(f"Trend Score: {result['trend_analysis']['trend_score']:.3f}")
            print(f"Trend Adjustment: +{result['trend_analysis']['risk_adjustment']:.1%}")
            print(f"Trend Summary: {predictor.trend_detector.get_trend_summary(result['trend_analysis'])}")
        
        # Symptom analysis
        if result['symptom_analysis']:
            print(f"Symptom Score: {result['symptom_analysis']['total_score']:.3f}")
            print(f"Symptom Summary: {result['symptom_analysis']['summary']}")
            if result['symptom_analysis']['details']:
                print("Symptom Details:")
                for detail in result['symptom_analysis']['details']:
                    print(f"  - {detail}")
        
        print(f"Total Risk Adjustment: +{result['total_risk_adjustment']:.1%}")
        print(f"Final Prediction: {result['final_prediction']}")
        print(f"Final Probabilities: {result['final_probabilities']}")
        
        if result['risk_factors']:
            print(f"Risk Factors: {', '.join(result['risk_factors'])}")
        
        if result['final_prediction'] != result['base_prediction']:
            print(f"WARNING: RISK LEVEL INCREASED DUE TO COMPREHENSIVE ANALYSIS!")

if __name__ == "__main__":
    main()
