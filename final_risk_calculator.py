import pandas as pd
import numpy as np
from typing import Dict, Tuple, Optional
from final_enhanced_model import FinalEnhancedRiskPredictor

class FinalRiskCalculator:
    def __init__(self):
        self.predictor = FinalEnhancedRiskPredictor.load_model('final_enhanced_model.pkl')
        
        # Risk level thresholds (0-1 scale)
        self.risk_thresholds = {
            'Low': (0.0, 0.4),
            'Medium': (0.4, 0.7),
            'High': (0.7, 1.0)
        }
        
        # Component weights for final risk calculation
        self.component_weights = {
            'ml_prediction': 0.5,      # Base ML model prediction
            'trend_analysis': 0.3,     # CBC trend detection
            'symptom_analysis': 0.2     # Clinical symptom extraction
        }
    
    def calculate_ml_risk_score(self, prediction: str, probabilities: Dict) -> float:
        """
        Convert ML prediction to 0-1 risk score
        
        Args:
            prediction: Risk level (Low, Medium, High)
            probabilities: Probability distribution from model
        
        Returns:
            Risk score between 0 and 1
        """
        risk_scores = {'Low': 0.2, 'Medium': 0.5, 'High': 0.8}
        
        # Base score from prediction
        base_score = risk_scores.get(prediction, 0.5)
        
        # Adjust based on probability confidence
        high_prob = probabilities.get('High', 0)
        confidence_boost = high_prob * 0.2  # Max 0.2 boost for high confidence
        
        return min(base_score + confidence_boost, 1.0)
    
    def calculate_trend_risk_score(self, trend_analysis: Optional[Dict]) -> float:
        """
        Convert trend analysis to 0-1 risk score
        
        Args:
            trend_analysis: Trend analysis results or None
        
        Returns:
            Risk score between 0 and 1
        """
        if not trend_analysis or not trend_analysis['has_concerning_trends']:
            return 0.0
        
        # Base score from trend score (0-1 scale)
        trend_score = trend_analysis['trend_score']
        
        # Normalize trend score (typical range 0-3, cap at 1.0)
        normalized_trend = min(trend_score / 3.0, 1.0)
        
        # Additional boost for severe trends
        severe_trends = len([details for details in trend_analysis['trend_details'].values() 
                           if details['trend_score'] >= 0.8])
        
        severity_boost = min(severe_trends * 0.1, 0.2)
        
        return min(normalized_trend + severity_boost, 1.0)
    
    def calculate_symptom_risk_score(self, symptom_analysis: Optional[Dict]) -> float:
        """
        Convert symptom analysis to 0-1 risk score
        
        Args:
            symptom_analysis: Symptom analysis results or None
        
        Returns:
            Risk score between 0 and 1
        """
        if not symptom_analysis:
            return 0.0
        
        # Base score from total symptom score (already 0-1 normalized)
        symptom_score = symptom_analysis['total_score']
        
        # Additional boost for severe symptoms
        severe_symptoms = len([info for info in symptom_analysis['symptoms'].values() 
                             if info['found'] and info['severity'] == 'severe'])
        
        severity_boost = min(severe_symptoms * 0.15, 0.3)
        
        return min(symptom_score + severity_boost, 1.0)
    
    def calculate_final_risk_score(self, current_data: pd.DataFrame, 
                                 patient_history: Optional[pd.DataFrame] = None,
                                 doctor_notes: Optional[pd.DataFrame] = None) -> Dict:
        """
        Calculate comprehensive final risk score combining all factors
        
        Args:
            current_data: Current CBC values
            patient_history: Historical CBC data for trend analysis
            doctor_notes: Doctor notes for symptom extraction
        
        Returns:
            Comprehensive risk assessment with final score and level
        """
        # Get comprehensive prediction
        result = self.predictor.predict_comprehensive(current_data, patient_history, doctor_notes)
        
        # Calculate individual component scores
        ml_score = self.calculate_ml_risk_score(result['base_prediction'], result['base_probabilities'])
        trend_score = self.calculate_trend_risk_score(result['trend_analysis'])
        symptom_score = self.calculate_symptom_risk_score(result['symptom_analysis'])
        
        # Calculate weighted final score
        weights = self.component_weights
        final_score = (
            ml_score * weights['ml_prediction'] +
            trend_score * weights['trend_analysis'] +
            symptom_score * weights['symptom_analysis']
        )
        
        # Ensure score is within bounds
        final_score = max(0.0, min(final_score, 1.0))
        
        # Determine risk level
        risk_level = self.determine_risk_level(final_score)
        
        # Build comprehensive result
        final_result = {
            'patient_id': result['patient_id'],
            'timestamp': result['timestamp'],
            'final_risk_score': round(final_score, 3),
            'risk_level': risk_level,
            'component_scores': {
                'ml_prediction': round(ml_score, 3),
                'trend_analysis': round(trend_score, 3),
                'symptom_analysis': round(symptom_score, 3)
            },
            'component_weights': weights,
            'detailed_analysis': result,
            'risk_interpretation': self.get_risk_interpretation(final_score, risk_level),
            'recommendations': self.get_recommendations(risk_level, result)
        }
        
        return final_result
    
    def determine_risk_level(self, score: float) -> str:
        """Determine risk level based on score"""
        for level, (min_val, max_val) in self.risk_thresholds.items():
            if min_val <= score < max_val:
                return level
        return 'High'  # Default to High for scores >= 0.7
    
    def get_risk_interpretation(self, score: float, level: str) -> str:
        """Generate human-readable risk interpretation"""
        interpretations = {
            'Low': f"Low risk (score: {score:.3f}) - Patient shows minimal hematological risk factors.",
            'Medium': f"Medium risk (score: {score:.3f}) - Patient exhibits moderate risk factors requiring monitoring.",
            'High': f"High risk (score: {score:.3f}) - Patient shows significant risk factors requiring immediate attention."
        }
        return interpretations.get(level, f"Unknown risk level (score: {score:.3f})")
    
    def get_recommendations(self, risk_level: str, analysis_result: Dict) -> list:
        """Generate appropriate recommendations based on risk level and analysis"""
        recommendations = []
        
        if risk_level == 'Low':
            recommendations.extend([
                "Continue routine monitoring",
                "Schedule regular follow-up appointments",
                "Maintain current treatment plan"
            ])
        elif risk_level == 'Medium':
            recommendations.extend([
                "Increase monitoring frequency",
                "Consider additional diagnostic tests",
                "Review treatment plan with specialist",
                "Schedule follow-up within 2-4 weeks"
            ])
        else:  # High
            recommendations.extend([
                "Immediate medical consultation required",
                "Consider urgent diagnostic evaluation",
                "Possible hospitalization for monitoring",
                "Review and adjust treatment plan immediately",
                "Specialist referral recommended"
            ])
        
        # Add specific recommendations based on analysis
        if analysis_result.get('trend_analysis', {}).get('has_concerning_trends'):
            recommendations.append("Monitor CBC trends closely")
        
        if analysis_result.get('symptom_analysis', {}).get('total_score', 0) > 0.5:
            recommendations.append("Address clinical symptoms with appropriate interventions")
        
        return recommendations
    
    def batch_calculate_risk(self, patient_data_list: list) -> pd.DataFrame:
        """
        Calculate risk scores for multiple patients
        
        Args:
            patient_data_list: List of tuples (current_data, patient_history, doctor_notes)
        
        Returns:
            DataFrame with risk scores for all patients
        """
        results = []
        
        for i, (current, history, notes) in enumerate(patient_data_list):
            try:
                risk_result = self.calculate_final_risk_score(current, history, notes)
                results.append({
                    'patient_id': risk_result['patient_id'],
                    'final_risk_score': risk_result['final_risk_score'],
                    'risk_level': risk_result['risk_level'],
                    'ml_score': risk_result['component_scores']['ml_prediction'],
                    'trend_score': risk_result['component_scores']['trend_analysis'],
                    'symptom_score': risk_result['component_scores']['symptom_analysis']
                })
            except Exception as e:
                print(f"Error processing patient {i+1}: {e}")
                continue
        
        return pd.DataFrame(results)

def main():
    """Demonstrate the final risk calculator"""
    print("=" * 80)
    print("FINAL RISK CALCULATOR DEMONSTRATION")
    print("=" * 80)
    
    calculator = FinalRiskCalculator()
    
    # Load test data
    patient_data = pd.read_csv('cbc_data_with_trends.csv')
    doctor_notes = pd.read_csv('doctor_notes.csv')
    
    # Test with sample patients
    test_patients = ['P001', 'P002', 'P003', 'P004', 'P005', 'P006']
    
    results = []
    
    for patient_id in test_patients:
        print(f"\n{'-' * 60}")
        print(f"PATIENT: {patient_id}")
        print(f"{'-' * 60}")
        
        # Get patient data
        history = patient_data[patient_data['PatientID'] == patient_id]
        notes = doctor_notes[doctor_notes['PatientID'] == patient_id]
        current = history.iloc[[-1]]  # Most recent record
        
        # Calculate final risk
        risk_result = calculator.calculate_final_risk_score(current, history, notes)
        
        # Display results
        print(f"Final Risk Score: {risk_result['final_risk_score']:.3f}")
        print(f"Risk Level: {risk_result['risk_level']}")
        print(f"Interpretation: {risk_result['risk_interpretation']}")
        
        print(f"\nComponent Breakdown:")
        print(f"  ML Prediction: {risk_result['component_scores']['ml_prediction']:.3f} (weight: {calculator.component_weights['ml_prediction']:.1f})")
        print(f"  Trend Analysis: {risk_result['component_scores']['trend_analysis']:.3f} (weight: {calculator.component_weights['trend_analysis']:.1f})")
        print(f"  Symptom Analysis: {risk_result['component_scores']['symptom_analysis']:.3f} (weight: {calculator.component_weights['symptom_analysis']:.1f})")
        
        print(f"\nRecommendations:")
        for i, rec in enumerate(risk_result['recommendations'], 1):
            print(f"  {i}. {rec}")
        
        results.append(risk_result)
    
    # Summary table
    print(f"\n{'-' * 60}")
    print("RISK SCORE SUMMARY")
    print(f"{'-' * 60}")
    
    summary_data = []
    for result in results:
        summary_data.append({
            'Patient': result['patient_id'],
            'Risk Score': result['final_risk_score'],
            'Risk Level': result['risk_level'],
            'ML': result['component_scores']['ml_prediction'],
            'Trend': result['component_scores']['trend_analysis'],
            'Symptoms': result['component_scores']['symptom_analysis']
        })
    
    summary_df = pd.DataFrame(summary_data)
    print(summary_df.to_string(index=False))
    
    # Risk distribution
    print(f"\nRisk Level Distribution:")
    distribution = summary_df['Risk Level'].value_counts()
    for level, count in distribution.items():
        percentage = (count / len(summary_df)) * 100
        print(f"  {level}: {count} patients ({percentage:.1f}%)")

if __name__ == "__main__":
    main()
