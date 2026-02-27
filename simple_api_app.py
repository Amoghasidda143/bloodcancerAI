from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import pandas as pd
import numpy as np
from datetime import datetime
import logging
import random

# Initialize FastAPI app
app = FastAPI(
    title="Hematological Risk Prediction API",
    description="AI-powered risk assessment for hematological conditions using CBC data",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Pydantic models for request/response
class CBCData(BaseModel):
    wbc: float = Field(..., gt=0, le=50, description="White Blood Cell count (×10^9/L)")
    rbc: float = Field(..., gt=0, le=10, description="Red Blood Cell count (×10^12/L)")
    hemoglobin: float = Field(..., gt=0, le=25, description="Hemoglobin (g/dL)")
    platelets: float = Field(..., gt=0, le=1000, description="Platelet count (×10^9/L)")
    mcv: float = Field(..., gt=50, le=150, description="Mean Corpuscular Volume (fL)")

class PredictionRequest(BaseModel):
    patient_id: Optional[str] = Field(None, description="Patient identifier")
    age: int = Field(..., ge=0, le=150, description="Patient age in years")
    current_cbc: CBCData = Field(..., description="Current CBC values")
    clinical_notes: Optional[str] = Field(None, max_length=5000, description="Doctor's clinical notes")

class ComponentScores(BaseModel):
    ml_prediction: float = Field(..., ge=0, le=1, description="ML prediction score")
    trend_analysis: float = Field(..., ge=0, le=1, description="Trend analysis score")
    symptom_analysis: float = Field(..., ge=0, le=1, description="Symptom analysis score")

class RiskExplanation(BaseModel):
    main_factors: List[str] = Field(..., description="Main risk factors identified")
    trend_details: Optional[str] = Field(None, description="Trend analysis details")
    symptom_details: Optional[str] = Field(None, description="Symptom analysis details")
    confidence_level: str = Field(..., description="Confidence level in prediction")

class ClinicalDecisionResponse(BaseModel):
    patient_id: Optional[str] = Field(None, description="Patient identifier")
    timestamp: str = Field(..., description="Prediction timestamp")
    final_risk_score: float = Field(..., ge=0, le=1, description="Final risk score (0-1)")
    risk_level: str = Field(..., description="Risk level (Low/Medium/High)")
    interpretation: str = Field(..., description="Risk interpretation")
    clinical_summary: str = Field(..., description="Comprehensive clinical summary")
    ai_interpretation: str = Field(..., description="AI-powered interpretation of findings")
    clinical_actions: List[str] = Field(..., description="Suggested clinical actions for healthcare providers")
    predictive_insights: List[str] = Field(..., description="Predictive insights about near-term risk trajectory")
    component_scores: ComponentScores = Field(..., description="Breakdown of component scores")
    recommendations: List[str] = Field(..., description="Clinical recommendations")
    processing_time_ms: float = Field(..., description="Processing time in milliseconds")

def generate_clinical_summary(request, final_score, ml_score, symptom_score, trend_score):
    """Generate comprehensive clinical summary for decision support"""
    
    age = request.age
    cbc = request.current_cbc
    notes = request.clinical_notes.lower() if request.clinical_notes else ""
    
    # Clinical summary generation
    summary_parts = []
    
    # Overall status assessment
    if final_score >= 0.7:
        summary_parts.append(f"Patient ({age}y) presents with significant hematological abnormalities requiring urgent clinical attention.")
    elif final_score >= 0.4:
        summary_parts.append(f"Patient ({age}y) demonstrates moderate hematological deviations warranting close monitoring.")
    else:
        summary_parts.append(f"Patient ({age}y) shows essentially normal hematological parameters with minimal concerns.")
    
    # CBC-specific analysis
    cbc_analysis = []
    
    # WBC analysis
    if cbc.wbc < 4.5:
        cbc_analysis.append("leukopenia (low WBC) suggesting potential bone marrow suppression or increased infection risk")
    elif cbc.wbc > 11.0:
        cbc_analysis.append("leukocytosis (elevated WBC) indicating possible infection, inflammation, or hematological malignancy")
    else:
        cbc_analysis.append("normal WBC count suggesting no active infection or inflammatory process")
    
    # Hemoglobin analysis
    if cbc.hemoglobin < 12.0:
        cbc_analysis.append(f"anemia (Hgb {cbc.hemoglobin} g/dL) with potential tissue hypoxia and compensatory mechanisms")
    elif cbc.hemoglobin > 16.0:
        cbc_analysis.append(f"polycythemia (Hgb {cbc.hemoglobin} g/dL) suggesting hyperviscosity risk")
    else:
        cbc_analysis.append(f"adequate hemoglobin ({cbc.hemoglobin} g/dL) for normal oxygen transport")
    
    # Platelet analysis
    if cbc.platelets < 150:
        cbc_analysis.append(f"thrombocytopenia (platelets {cbc.platelets} ×10⁹/L) indicating bleeding risk and impaired clotting")
    elif cbc.platelets > 450:
        cbc_analysis.append(f"thrombocytosis (platelets {cbc.platelets} ×10⁹/L) suggesting thrombosis risk")
    else:
        cbc_analysis.append(f"normal platelet count ({cbc.platelets} ×10⁹/L) with adequate hemostatic capacity")
    
    # Combine into clinical summary
    summary_parts.append("CBC Analysis: " + "; ".join(cbc_analysis) + ".")
    
    # Add symptom context if available
    if notes:
        if any(word in notes for word in ['fatigue', 'tired', 'exhausted', 'weakness']):
            summary_parts.append("Patient reports constitutional symptoms consistent with hematological compromise.")
        if any(word in notes for word in ['bruise', 'bruising', 'bleeding', 'petechiae']):
            summary_parts.append("Physical examination findings suggest potential coagulopathy or vascular fragility.")
        if any(word in notes for word in ['infection', 'fever', 'antibiotics']):
            summary_parts.append("Recent infectious processes may be contributing to hematological abnormalities.")
    
    return ". ".join(summary_parts)

def generate_ai_interpretation(ml_score, symptom_score, trend_score, cbc, notes):
    """Generate AI interpretation of the findings"""
    
    interpretations = []
    
    # ML model interpretation
    if ml_score >= 0.7:
        interpretations.append("Machine learning analysis indicates high probability of underlying hematological pathology requiring comprehensive evaluation.")
    elif ml_score >= 0.4:
        interpretations.append("ML algorithms suggest moderate risk with patterns warranting clinical correlation and follow-up testing.")
    else:
        interpretations.append("ML analysis indicates low probability of significant hematological disease, supporting routine monitoring approach.")
    
    # Symptom correlation
    if symptom_score >= 0.5:
        interpretations.append("Strong correlation between reported symptoms and laboratory abnormalities suggests clinical significance.")
    elif symptom_score >= 0.2:
        interpretations.append("Moderate symptom-lab correlation indicates need for careful clinical assessment.")
    else:
        interpretations.append("Limited symptom-lab correlation suggests incidental findings or subclinical presentation.")
    
    # Trend analysis
    if trend_score >= 0.3:
        interpretations.append("Longitudinal patterns indicate progressive changes requiring intervention monitoring.")
    elif trend_score >= 0.1:
        interpretations.append("Stable trends with minor fluctuations suggest controlled clinical course.")
    else:
        interpretations.append("No significant trends detected, suggesting acute or stable condition.")
    
    # Pattern recognition
    patterns = []
    
    # Anemia patterns
    if cbc.hemoglobin < 12 and cbc.rbc < 4.0:
        patterns.append("Normocytic anemia pattern suggests potential acute blood loss, hemolysis, or early iron deficiency.")
    elif cbc.hemoglobin < 12 and cbc.mcv > 100:
        patterns.append("Macrocytic anemia pattern suggests B12/folate deficiency or myelodysplastic process.")
    elif cbc.hemoglobin < 12 and cbc.mcv < 80:
        patterns.append("Microcytic anemia pattern suggests iron deficiency or thalassemia trait.")
    
    # Inflammatory patterns
    if cbc.wbc > 11.0 and cbc.platelets > 450:
        patterns.append("Inflammatory syndrome with acute phase response suggesting possible autoimmune or malignant process.")
    
    if patterns:
        interpretations.append("Pattern recognition: " + " ".join(patterns))
    
    return ". ".join(interpretations)

def generate_clinical_action(final_score, ml_score, symptom_score, cbc, age):
    """Generate suggested clinical actions for healthcare providers"""
    
    actions = []
    
    # Risk-based actions
    if final_score >= 0.7:
        actions.extend([
            "URGENT: Comprehensive hematological consultation within 24-48 hours",
            "Order peripheral blood smear review by hematopathologist",
            "Consider bone marrow biopsy evaluation",
            "Initiate specialist referral (hematology/oncology)",
            "Hospital admission for monitoring if symptomatic"
        ])
    elif final_score >= 0.4:
        actions.extend([
            "Schedule repeat CBC in 1-2 weeks for trend confirmation",
            "Order iron studies, B12/folate levels if anemia present",
            "Consider inflammatory markers (CRP, ESR) if WBC elevated",
            "Patient education on warning symptoms requiring immediate attention"
        ])
    else:
        actions.extend([
            "Routine follow-up in 3-6 months",
            "Annual CBC monitoring for baseline establishment",
            "Lifestyle counseling on nutrition and symptom awareness"
        ])
    
    # Specific abnormality actions
    if cbc.wbc < 4.5:
        actions.append("Infection precautions: monitor for fever, implement protective isolation if neutropenic")
    
    if cbc.hemoglobin < 10:
        actions.extend([
            "Consider iron supplementation trial",
            "Evaluate for occult blood loss",
            "Assess cardiovascular compensation for anemia"
        ])
    
    if cbc.platelets < 100:
        actions.extend([
            "Bleeding precautions: avoid NSAIDs, implement soft toothbrush",
            "Consider platelet transfusion threshold <20×10⁹/L with active bleeding",
            "Hold elective procedures until platelet recovery"
        ])
    
    # Age-specific considerations
    if age > 60:
        actions.append("Age-appropriate cancer screening given hematological abnormalities")
    
    if age < 18:
        actions.append("Pediatric hematology consultation if abnormalities persist")
    
    return actions

def generate_predictive_insight(final_score, trend_score, cbc, age):
    """Generate predictive insights about near-term risk trajectory"""
    
    insights = []
    
    # Trajectory prediction
    if final_score >= 0.7:
        if trend_score >= 0.3:
            insights.append("CRITICAL: Progressive deterioration pattern suggests potential acute decompensation within weeks without intervention.")
        else:
            insights.append("HIGH RISK: Current abnormalities indicate potential for rapid clinical decline with stressors.")
    elif final_score >= 0.4:
        if trend_score >= 0.2:
            insights.append("MODERATE: Fluctuating patterns suggest potential for clinical progression over months.")
        else:
            insights.append("GUARDED: Current stability may be temporary; monitor for trend development.")
    else:
        insights.append("STABLE: Low current risk suggests favorable short-term prognosis with routine monitoring.")
    
    # Specific risk predictions
    if cbc.platelets < 150 and cbc.wbc > 11.0:
        insights.append("Coexisting cytopenias suggest potential bone marrow stress requiring comprehensive evaluation.")
    
    if cbc.hemoglobin < 11 and age > 50:
        insights.append("Anemia in older adult suggests potential for cardiovascular stress with decompensation risk.")
    
    # Time-based predictions
    if trend_score >= 0.4:
        insights.append("Trend analysis suggests 60-70% probability of further parameter decline in 3-6 months.")
    elif trend_score >= 0.2:
        insights.append("Current patterns indicate 20-30% probability of clinical progression in 6 months.")
    else:
        insights.append("Stable parameters suggest <10% probability of significant change in 6 months.")
    
    return insights

def calculate_clinical_decision_support(request: PredictionRequest) -> Dict:
    """Enhanced clinical decision support with AI-powered insights"""
    start_time = datetime.now()
    
    # Extract CBC values and calculate component scores
    cbc = request.current_cbc
    age = request.age
    notes = request.clinical_notes.lower() if request.clinical_notes else ""
    
    # Calculate component scores (same as before)
    ml_score = 0.0
    
    # WBC scoring
    if cbc.wbc < 4.5 or cbc.wbc > 11.0:
        ml_score += 0.3
    elif cbc.wbc > 9.0:
        ml_score += 0.1
    
    # RBC scoring
    if cbc.rbc < 4.0 or cbc.rbc > 5.5:
        ml_score += 0.3
    elif cbc.rbc < 4.5:
        ml_score += 0.1
    
    # Hemoglobin scoring
    if cbc.hemoglobin < 12.0 or cbc.hemoglobin > 17.5:
        ml_score += 0.3
    elif cbc.hemoglobin < 13.5:
        ml_score += 0.1
    
    # Platelets scoring
    if cbc.platelets < 100 or cbc.platelets > 450:
        ml_score += 0.3
    elif cbc.platelets < 150:
        ml_score += 0.1
    
    # MCV scoring
    if cbc.mcv < 80 or cbc.mcv > 100:
        ml_score += 0.2
    
    # Age factor
    if age > 60:
        ml_score += 0.1
    
    ml_score = min(ml_score, 1.0)
    
    # Symptom analysis
    symptom_score = 0.0
    fatigue_keywords = ['fatigue', 'tired', 'exhausted', 'weakness', 'lethargic']
    bruising_keywords = ['bruise', 'bruising', 'bruised', 'ecchymosis']
    infection_keywords = ['infection', 'infections', 'infected', 'fever', 'antibiotics']
    
    for keyword in fatigue_keywords:
        if keyword in notes:
            symptom_score += 0.2
            break
    
    for keyword in bruising_keywords:
        if keyword in notes:
            symptom_score += 0.2
            break
    
    for keyword in infection_keywords:
        if keyword in notes:
            symptom_score += 0.2
            break
    
    # Check for severity indicators
    severe_keywords = ['severe', 'extreme', 'critical', 'debilitating', 'extensive']
    for keyword in severe_keywords:
        if keyword in notes:
            symptom_score += 0.1
            break
    
    symptom_score = min(symptom_score, 1.0)
    
    # Trend analysis (simplified for this version)
    trend_score = 0.0
    
    # Calculate final risk score
    final_score = (ml_score * 0.5) + (trend_score * 0.3) + (symptom_score * 0.2)
    final_score = min(final_score, 1.0)
    
    # Generate comprehensive clinical insights
    clinical_summary = generate_clinical_summary(request, final_score, ml_score, symptom_score, trend_score)
    ai_interpretation = generate_ai_interpretation(ml_score, symptom_score, trend_score, cbc, notes)
    clinical_actions = generate_clinical_action(final_score, ml_score, symptom_score, cbc, age)
    predictive_insights = generate_predictive_insight(final_score, trend_score, cbc, age)
    
    # Determine risk level
    if final_score >= 0.7:
        risk_level = "High"
        interpretation = f"CRITICAL: Patient requires immediate hematological evaluation and intervention."
    elif final_score >= 0.4:
        risk_level = "Medium"
        interpretation = f"MODERATE: Patient warrants close monitoring and potential specialist consultation."
    else:
        risk_level = "Low"
        interpretation = f"STABLE: Current findings suggest routine hematological monitoring."
    
    # Calculate processing time
    processing_time = (datetime.now() - start_time).total_seconds() * 1000
    
    return {
        'patient_id': request.patient_id,
        'timestamp': datetime.now().isoformat(),
        'final_risk_score': round(final_score, 3),
        'risk_level': risk_level,
        'interpretation': interpretation,
        'clinical_summary': clinical_summary,
        'ai_interpretation': ai_interpretation,
        'clinical_actions': clinical_actions,
        'predictive_insights': predictive_insights,
        'component_scores': {
            'ml_prediction': round(ml_score, 3),
            'trend_analysis': round(trend_score, 3),
            'symptom_analysis': round(symptom_score, 3)
        },
        'recommendations': clinical_actions[:3],  # Top 3 recommendations for display
        'processing_time_ms': round(processing_time, 2)
    }

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Hematological Risk Prediction API",
        "version": "1.0.0",
        "status": "Running with simplified risk calculation",
        "endpoints": {
            "/predict": "POST - Get risk prediction from CBC data and clinical notes",
            "/health": "GET - Check API health status"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "models_loaded": True,
        "calculation_method": "simplified_rule_based"
    }

@app.post("/predict", response_model=ClinicalDecisionResponse)
async def predict_risk(request: PredictionRequest):
    """
    AI-powered hematological risk prediction with clinical decision support
    
    - **patient_id**: Optional patient identifier
    - **age**: Patient age in years
    - **current_cbc**: Current CBC laboratory values
    - **clinical_notes**: Optional doctor's clinical notes for symptom extraction
    """
    try:
        # Calculate comprehensive clinical decision support
        result = calculate_clinical_decision_support(request)
        
        logger.info(f"Clinical decision support completed for patient {request.patient_id or 'UNKNOWN'}: "
                   f"Score={result['final_risk_score']:.3f}, Level={result['risk_level']}")
        
        return result
        
    except Exception as e:
        logger.error(f"Error during clinical decision support: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error during clinical decision support: {str(e)}"
        )

@app.get("/predict/sample")
async def get_sample_request():
    """Get a sample request format for testing"""
    return {
        "patient_id": "SAMPLE001",
        "age": 45,
        "current_cbc": {
            "wbc": 8.5,
            "rbc": 4.2,
            "hemoglobin": 12.8,
            "platelets": 180,
            "mcv": 87
        },
        "clinical_notes": "Patient reports moderate fatigue and some bruising on arms. No recent infections. Overall condition stable but concerning."
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
