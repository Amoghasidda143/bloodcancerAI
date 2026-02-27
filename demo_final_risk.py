import pandas as pd
import numpy as np
from final_risk_calculator import FinalRiskCalculator
from final_enhanced_model import FinalEnhancedRiskPredictor

def create_demo_scenarios():
    """Create diverse demonstration scenarios"""
    
    # Scenario 1: Critical patient - all high risk factors
    critical_patient = pd.DataFrame({
        'PatientID': ['DEMO_CRITICAL'],
        'Timestamp': ['2024-03-01'],
        'WBC': [15.2],
        'RBC': [3.2],
        'Hemoglobin': [9.5],
        'Platelets': [80],
        'MCV': [75],
        'Age': [62]
    })
    
    critical_history = pd.DataFrame({
        'PatientID': ['DEMO_CRITICAL'] * 4,
        'Timestamp': pd.date_range(start='2024-01-01', periods=4, freq='2W'),
        'WBC': [8.0, 10.5, 13.0, 15.2],  # Rapidly rising
        'RBC': [4.2, 3.8, 3.5, 3.2],    # Falling
        'Hemoglobin': [12.5, 11.5, 10.5, 9.5],  # Falling
        'Platelets': [200, 150, 110, 80],  # Falling
        'MCV': [88, 87, 86, 75],
        'Age': [62] * 4
    })
    
    critical_notes = pd.DataFrame({
        'PatientID': ['DEMO_CRITICAL'],
        'Timestamp': ['2024-03-01'],
        'DoctorNote': ['Patient presents with extreme fatigue preventing all daily activities. Extensive severe bruising covering entire body. Multiple recurrent infections requiring hospitalization. Critical condition.']
    })
    
    # Scenario 2: Borderline patient - mixed factors
    borderline_patient = pd.DataFrame({
        'PatientID': ['DEMO_BORDERLINE'],
        'Timestamp': ['2024-03-01'],
        'WBC': [7.8],
        'RBC': [4.3],
        'Hemoglobin': [12.8],
        'Platelets': [180],
        'MCV': [88],
        'Age': [45]
    })
    
    borderline_history = pd.DataFrame({
        'PatientID': ['DEMO_BORDERLINE'] * 4,
        'Timestamp': pd.date_range(start='2024-01-01', periods=4, freq='2W'),
        'WBC': [6.5, 7.0, 7.5, 7.8],  # Slight increase
        'RBC': [4.5, 4.4, 4.4, 4.3],  # Slight decrease
        'Hemoglobin': [13.2, 13.0, 12.9, 12.8],  # Slight decrease
        'Platelets': [200, 195, 188, 180],  # Slight decrease
        'MCV': [87, 87, 88, 88],
        'Age': [45] * 4
    })
    
    borderline_notes = pd.DataFrame({
        'PatientID': ['DEMO_BORDERLINE'],
        'Timestamp': ['2024-03-01'],
        'DoctorNote': ['Patient reports moderate fatigue affecting work performance. Some minor bruising noticed on arms. No recent infections. Overall condition stable but concerning.']
    })
    
    # Scenario 3: Healthy patient - all good factors
    healthy_patient = pd.DataFrame({
        'PatientID': ['DEMO_HEALTHY'],
        'Timestamp': ['2024-03-01'],
        'WBC': [5.8],
        'RBC': [5.1],
        'Hemoglobin': [15.2],
        'Platelets': [310],
        'MCV': [91],
        'Age': [29]
    })
    
    healthy_history = pd.DataFrame({
        'PatientID': ['DEMO_HEALTHY'] * 4,
        'Timestamp': pd.date_range(start='2024-01-01', periods=4, freq='2W'),
        'WBC': [5.5, 5.6, 5.9, 5.8],  # Stable
        'RBC': [4.9, 5.0, 5.2, 5.1],  # Stable/good
        'Hemoglobin': [14.8, 14.9, 15.3, 15.2],  # Stable/good
        'Platelets': [295, 300, 315, 310],  # Stable/good
        'MCV': [90, 90, 92, 91],
        'Age': [29] * 4
    })
    
    healthy_notes = pd.DataFrame({
        'PatientID': ['DEMO_HEALTHY'],
        'Timestamp': ['2024-03-01'],
        'DoctorNote': ['Patient reports excellent health and energy levels. Very active lifestyle. No bruising, infections, or health concerns. Routine check-up shows all normal.']
    })
    
    # Scenario 4: Improving patient - bad history but current improvement
    improving_patient = pd.DataFrame({
        'PatientID': ['DEMO_IMPROVING'],
        'Timestamp': ['2024-03-01'],
        'WBC': [6.2],
        'RBC': [4.6],
        'Hemoglobin': [13.8],
        'Platelets': [240],
        'MCV': [89],
        'Age': [51]
    })
    
    improving_history = pd.DataFrame({
        'PatientID': ['DEMO_IMPROVING'] * 4,
        'Timestamp': pd.date_range(start='2024-01-01', periods=4, freq='2W'),
        'WBC': [14.0, 11.0, 8.5, 6.2],  # Improving
        'RBC': [3.2, 3.6, 4.2, 4.6],    # Improving
        'Hemoglobin': [10.0, 11.2, 12.5, 13.8],  # Improving
        'Platelets': [90, 140, 190, 240],  # Improving
        'MCV': [82, 85, 87, 89],
        'Age': [51] * 4
    })
    
    improving_notes = pd.DataFrame({
        'PatientID': ['DEMO_IMPROVING'],
        'Timestamp': ['2024-03-01'],
        'DoctorNote': ['Patient showing significant improvement. Mild fatigue remains but much better than before. Bruising mostly resolved. No recent infections. Treatment appears effective.']
    })
    
    return [
        (critical_patient, critical_history, critical_notes, "Critical Patient - All High Risk Factors"),
        (borderline_patient, borderline_history, borderline_notes, "Borderline Patient - Mixed Risk Factors"),
        (healthy_patient, healthy_history, healthy_notes, "Healthy Patient - All Good Factors"),
        (improving_patient, improving_history, improving_notes, "Improving Patient - Recovery in Progress")
    ]

def run_comprehensive_demo():
    """Run comprehensive demonstration of final risk calculator"""
    print("=" * 100)
    print("COMPREHENSIVE FINAL RISK CALCULATOR DEMONSTRATION")
    print("=" * 100)
    
    calculator = FinalRiskCalculator()
    
    scenarios = create_demo_scenarios()
    
    print("RISK CALCULATION METHODOLOGY:")
    print("-" * 50)
    print("Final Risk Score = (ML Prediction × 0.5) + (Trend Analysis × 0.3) + (Symptom Analysis × 0.2)")
    print("Risk Levels: Low (0.0-0.4), Medium (0.4-0.7), High (0.7-1.0)")
    print()
    
    all_results = []
    
    for i, (current, history, notes, description) in enumerate(scenarios, 1):
        print(f"{'=' * 100}")
        print(f"SCENARIO {i}: {description}")
        print(f"{'=' * 100}")
        
        # Display current CBC values
        print("Current CBC Values:")
        cbc_values = current[['WBC', 'RBC', 'Hemoglobin', 'Platelets', 'MCV', 'Age']].iloc[0]
        for param, value in cbc_values.items():
            print(f"  {param:12}: {value:6.1f}")
        
        # Display doctor note
        print(f"\nClinical Note: {notes['DoctorNote'].iloc[0]}")
        
        # Calculate final risk
        risk_result = calculator.calculate_final_risk_score(current, history, notes)
        
        print(f"\n{'-' * 60}")
        print("FINAL RISK ASSESSMENT")
        print(f"{'-' * 60}")
        
        # Main results
        print(f"Final Risk Score: {risk_result['final_risk_score']:.3f}")
        print(f"Risk Level: {risk_result['risk_level']}")
        print(f"Interpretation: {risk_result['risk_interpretation']}")
        
        # Component breakdown
        print(f"\nComponent Analysis:")
        components = risk_result['component_scores']
        weights = risk_result['component_weights']
        
        for component, score in components.items():
            weight = weights[component]
            contribution = score * weight
            print(f"  {component:15}: {score:6.3f} × {weight:.1f} = {contribution:6.3f}")
        
        print(f"  {'FINAL SCORE':15}: {'':6}     = {risk_result['final_risk_score']:6.3f}")
        
        # Risk level explanation
        print(f"\nRisk Level Classification:")
        thresholds = calculator.risk_thresholds
        for level, (min_val, max_val) in thresholds.items():
            status = "<- CURRENT" if level == risk_result['risk_level'] else ""
            print(f"  {level:8}: {min_val:4.1f} - {max_val:4.1f} {status}")
        
        # Recommendations
        print(f"\nClinical Recommendations:")
        for i, rec in enumerate(risk_result['recommendations'], 1):
            print(f"  {i}. {rec}")
        
        # Risk factor details
        detailed = risk_result['detailed_analysis']
        print(f"\nRisk Factor Details:")
        
        if detailed['trend_analysis'] and detailed['trend_analysis']['has_concerning_trends']:
            from trend_detection import TrendDetector
            temp_detector = TrendDetector()
            print(f"  Trend Factors: {temp_detector.get_trend_summary(detailed['trend_analysis'])}")
        
        if detailed['symptom_analysis'] and detailed['symptom_analysis']['total_score'] > 0:
            print(f"  Symptom Factors: {detailed['symptom_analysis']['summary']}")
        
        all_results.append({
            'Scenario': description.split(' - ')[0],
            'Final Score': risk_result['final_risk_score'],
            'Risk Level': risk_result['risk_level'],
            'ML Score': components['ml_prediction'],
            'Trend Score': components['trend_analysis'],
            'Symptom Score': components['symptom_analysis']
        })
    
    # Summary comparison
    print(f"\n{'=' * 100}")
    print("SCENARIO COMPARISON SUMMARY")
    print(f"{'=' * 100}")
    
    summary_df = pd.DataFrame(all_results)
    print(summary_df.to_string(index=False))
    
    # Risk distribution analysis
    print(f"\nRisk Distribution Across Scenarios:")
    distribution = summary_df['Risk Level'].value_counts()
    for level, count in distribution.items():
        percentage = (count / len(summary_df)) * 100
        print(f"  {level}: {count} scenarios ({percentage:.1f}%)")
    
    # Component analysis
    print(f"\nAverage Component Scores:")
    for component in ['ML Score', 'Trend Score', 'Symptom Score']:
        avg_score = summary_df[component].mean()
        print(f"  {component}: {avg_score:.3f}")
    
    print(f"\n{'=' * 100}")
    print("DEMONSTRATION COMPLETE")
    print("=" * 100)
    print("The Final Risk Calculator successfully integrates:")
    print("+ Machine Learning predictions from CBC values")
    print("+ Trend detection from longitudinal patient data")
    print("+ Symptom extraction from clinical notes")
    print("+ Unified 0-1 risk scoring system")
    print("+ Actionable clinical recommendations")
    print("+ Comprehensive risk factor analysis")

if __name__ == "__main__":
    run_comprehensive_demo()
