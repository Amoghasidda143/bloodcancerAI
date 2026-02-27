import re
import pandas as pd
from typing import Dict, List, Tuple

class SymptomExtractor:
    def __init__(self):
        # Define symptom keywords and their severity weights
        self.symptom_keywords = {
            'fatigue': {
                'keywords': ['fatigue', 'tired', 'tiredness', 'exhausted', 'exhaustion', 'weary', 'weakness', 'lethargic', 'no energy', 'lack of energy'],
                'severity_keywords': {
                    'mild': ['mild', 'slight', 'occasional', 'some'],
                    'moderate': ['moderate', 'increased', 'significant'],
                    'severe': ['severe', 'extreme', 'critical', 'debilitating', 'preventing daily activities', 'unable to work']
                },
                'base_weight': 0.3
            },
            'bruising': {
                'keywords': ['bruise', 'bruising', 'bruised', 'ecchymosis', 'hematoma', 'purple spots', 'blood spots'],
                'severity_keywords': {
                    'mild': ['minor', 'small', 'some', 'slight'],
                    'moderate': ['multiple', 'increased', 'several'],
                    'severe': ['extensive', 'widespread', 'severe', 'all over body', 'throughout body']
                },
                'base_weight': 0.4
            },
            'infections': {
                'keywords': ['infection', 'infections', 'infected', 'uti', 'urinary tract infection', 'respiratory infection', 
                           'pneumonia', 'sick', 'illness', 'fever', 'antibiotics'],
                'severity_keywords': {
                    'mild': ['occasional', 'single', 'treated'],
                    'moderate': ['frequent', 'multiple', 'recurring'],
                    'severe': ['recurrent', 'multiple infections', 'hospitalization', 'severe infection', 'emergency']
                },
                'base_weight': 0.5
            }
        }
        
        # Negative indicators (symptoms NOT present)
        self.negation_words = ['no', 'without', 'absence of', 'none', 'not', 'denies', 'negative for']
    
    def preprocess_text(self, text: str) -> str:
        """Preprocess text for analysis"""
        # Convert to lowercase
        text = text.lower()
        # Remove punctuation
        text = re.sub(r'[^\w\s]', ' ', text)
        return text
    
    def check_negation(self, text: str, symptom_span: Tuple[int, int]) -> bool:
        """Check if symptom is negated in the text"""
        # Look for negation words before the symptom
        start_pos = max(0, symptom_span[0] - 50)  # Look 50 characters before
        context = text[start_pos:symptom_span[0]].lower()
        
        for negation in self.negation_words:
            if negation in context:
                return True
        return False
    
    def extract_symptoms(self, text: str) -> Dict:
        """
        Extract symptoms from doctor notes text
        
        Returns:
            Dictionary with symptom scores and details
        """
        if not text or pd.isna(text):
            return {'total_score': 0, 'symptoms': {}, 'details': []}
        
        original_text = text
        text = self.preprocess_text(text)
        
        symptoms_found = {}
        details = []
        total_score = 0
        
        for symptom_name, symptom_config in self.symptom_keywords.items():
            symptom_info = {
                'found': False,
                'severity': 'none',
                'score': 0,
                'mentions': []
            }
            
            # Check for each keyword
            for keyword in symptom_config['keywords']:
                # Find all occurrences of the keyword
                for match in re.finditer(r'\b' + re.escape(keyword) + r'\b', text):
                    # Check if negated
                    if not self.check_negation(original_text, (match.start(), match.end())):
                        symptom_info['found'] = True
                        symptom_info['mentions'].append({
                            'keyword': keyword,
                            'position': match.start(),
                            'context': original_text[max(0, match.start()-20):match.end()+20]
                        })
            
            if symptom_info['found']:
                # Determine severity
                severity_score = 0
                detected_severity = 'mild'
                
                for severity_level, severity_keywords in symptom_config['severity_keywords'].items():
                    for sev_keyword in severity_keywords:
                        if sev_keyword in text:
                            level_score = {'mild': 1, 'moderate': 2, 'severe': 3}[severity_level]
                            if level_score > severity_score:
                                severity_score = level_score
                                detected_severity = severity_level
                
                # Calculate symptom score
                base_weight = symptom_config['base_weight']
                severity_multiplier = {'mild': 1.0, 'moderate': 1.5, 'severe': 2.0}[detected_severity]
                symptom_info['score'] = base_weight * severity_multiplier
                symptom_info['severity'] = detected_severity
                
                total_score += symptom_info['score']
            
            symptoms_found[symptom_name] = symptom_info
        
        # Generate human-readable details
        for symptom_name, info in symptoms_found.items():
            if info['found']:
                details.append(f"{symptom_name.capitalize()}: {info['severity']} (score: {info['score']:.2f})")
        
        return {
            'total_score': min(total_score, 1.0),  # Cap at 1.0
            'symptoms': symptoms_found,
            'details': details,
            'summary': self._generate_summary(symptoms_found)
        }
    
    def _generate_summary(self, symptoms_found: Dict) -> str:
        """Generate human-readable summary of findings"""
        found_symptoms = [name for name, info in symptoms_found.items() if info['found']]
        
        if not found_symptoms:
            return "No concerning symptoms detected"
        
        summary_parts = []
        for symptom in found_symptoms:
            info = symptoms_found[symptom]
            if info['severity'] != 'mild':
                summary_parts.append(f"{symptom} ({info['severity']})")
            else:
                summary_parts.append(symptom)
        
        return f"Symptoms detected: {', '.join(summary_parts)}"
    
    def get_risk_adjustment(self, symptom_analysis: Dict) -> float:
        """
        Calculate risk adjustment based on symptom analysis
        
        Returns:
            Risk adjustment factor (0.0 to 0.5)
        """
        if not symptom_analysis or symptom_analysis['total_score'] == 0:
            return 0.0
        
        # Base adjustment on total symptom score
        base_adjustment = symptom_analysis['total_score'] * 0.4  # Max 40% increase
        
        # Additional adjustment for severe symptoms
        severe_symptoms = [name for name, info in symptom_analysis['symptoms'].items() 
                          if info['found'] and info['severity'] == 'severe']
        
        if severe_symptoms:
            base_adjustment += 0.1  # Additional 10% for severe symptoms
        
        return min(base_adjustment, 0.5)  # Cap at 50% total increase

def load_patient_notes(patient_id: str, data_path: str = 'doctor_notes.csv') -> pd.DataFrame:
    """Load doctor notes for a specific patient"""
    df = pd.read_csv(data_path)
    return df[df['PatientID'] == patient_id].copy()

# Example usage and testing
if __name__ == "__main__":
    extractor = SymptomExtractor()
    
    # Test cases
    test_notes = [
        "Patient reports normal energy levels, no complaints.",
        "Mild fatigue noted, possibly due to increased work stress.",
        "Severe fatigue and multiple bruises observed. Recent infection treated with antibiotics.",
        "Extreme fatigue preventing daily activities. Widespread bruising. Multiple infections requiring hospitalization.",
        "No signs of bruising or infection. Energy levels good."
    ]
    
    print("SYMPTOM EXTRACTION TEST RESULTS")
    print("=" * 50)
    
    for i, note in enumerate(test_notes, 1):
        print(f"\nTest {i}: {note}")
        result = extractor.extract_symptoms(note)
        print(f"Total Score: {result['total_score']:.3f}")
        print(f"Summary: {result['summary']}")
        print(f"Risk Adjustment: +{extractor.get_risk_adjustment(result):.1%}")
        
        if result['details']:
            print("Details:")
            for detail in result['details']:
                print(f"  - {detail}")
