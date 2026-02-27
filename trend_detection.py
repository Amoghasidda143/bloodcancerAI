import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Tuple

class TrendDetector:
    def __init__(self):
        # Define concerning trends (parameter: direction, threshold)
        self.concerning_trends = {
            'WBC': {'direction': 'increasing', 'threshold': 0.15},  # 15% increase
            'RBC': {'direction': 'decreasing', 'threshold': 0.10},   # 10% decrease
            'Hemoglobin': {'direction': 'decreasing', 'threshold': 0.08},  # 8% decrease
            'Platelets': {'direction': 'decreasing', 'threshold': 0.20},    # 20% decrease
            'MCV': {'direction': 'increasing', 'threshold': 0.05},    # 5% increase
        }
    
    def calculate_trend_score(self, patient_data: pd.DataFrame) -> Dict:
        """
        Calculate trend scores based on progressive deviations
        Returns dictionary with trend analysis and risk adjustment
        """
        if len(patient_data) < 2:
            return {'trend_score': 0, 'trend_details': {}, 'risk_adjustment': 0}
        
        # Sort by timestamp
        patient_data = patient_data.sort_values('Timestamp')
        
        trend_details = {}
        total_trend_score = 0
        
        for param, config in self.concerning_trends.items():
            if param not in patient_data.columns:
                continue
                
            values = patient_data[param].values
            if len(values) < 2:
                continue
            
            # Calculate trend direction and magnitude
            recent_values = values[-3:] if len(values) >= 3 else values
            if len(recent_values) >= 2:
                # Calculate percentage change
                if config['direction'] == 'increasing':
                    change = (recent_values[-1] - recent_values[0]) / recent_values[0]
                else:  # decreasing
                    change = (recent_values[0] - recent_values[-1]) / recent_values[0]
                
                # Check if trend exceeds threshold
                if change > config['threshold']:
                    trend_score = min(change * 2, 1.0)  # Cap at 1.0
                    trend_details[param] = {
                        'direction': config['direction'],
                        'change_percent': change * 100,
                        'trend_score': trend_score,
                        'values': recent_values.tolist()
                    }
                    total_trend_score += trend_score
        
        # Calculate risk adjustment based on trend score
        risk_adjustment = min(total_trend_score * 0.3, 0.5)  # Max 50% increase
        
        return {
            'trend_score': total_trend_score,
            'trend_details': trend_details,
            'risk_adjustment': risk_adjustment,
            'has_concerning_trends': len(trend_details) > 0
        }
    
    def get_trend_summary(self, trend_analysis: Dict) -> str:
        """Generate human-readable trend summary"""
        if not trend_analysis['has_concerning_trends']:
            return "No concerning trends detected"
        
        summary = []
        for param, details in trend_analysis['trend_details'].items():
            direction = "increasing" if details['direction'] == 'increasing' else "decreasing"
            summary.append(f"{param} {direction} {details['change_percent']:.1f}%")
        
        return f"Concerning trends: {', '.join(summary)}"

def load_patient_history(patient_id: str, data_path: str = 'cbc_data_with_trends.csv') -> pd.DataFrame:
    """Load historical data for a specific patient"""
    df = pd.read_csv(data_path)
    return df[df['PatientID'] == patient_id].copy()

# Example usage
if __name__ == "__main__":
    detector = TrendDetector()
    
    # Test with sample patient
    patient_data = load_patient_history('P001')
    trend_analysis = detector.calculate_trend_score(patient_data)
    
    print("Trend Analysis Results:")
    print(f"Patient: P001")
    print(f"Trend Score: {trend_analysis['trend_score']:.3f}")
    print(f"Risk Adjustment: +{trend_analysis['risk_adjustment']:.1%}")
    print(f"Summary: {detector.get_trend_summary(trend_analysis)}")
    
    if trend_analysis['trend_details']:
        print("\nDetailed Trends:")
        for param, details in trend_analysis['trend_details'].items():
            print(f"  {param}: {details['direction']} {details['change_percent']:.1f}% "
                  f"(Score: {details['trend_score']:.3f})")
