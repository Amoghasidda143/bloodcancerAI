from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import pandas as pd
import numpy as np
from datetime import datetime
import logging

# Import our risk calculation components
from final_risk_calculator import FinalRiskCalculator

# Initialize FastAPI app
app = FastAPI(
    title="Hematological Risk Prediction API",
    description="AI-powered risk assessment for hematological conditions using CBC data, trend analysis, and symptom extraction",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for development
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize risk calculator (load models)
risk_calculator = None
try:
    risk_calculator = FinalRiskCalculator()
    logger.info("Risk calculator initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize risk calculator: {e}")
    logger.info("API will start but risk prediction will be unavailable")

# Pydantic models for request/response
class CBCData(BaseModel):
    wbc: float = Field(..., gt=0, le=50, description="White Blood Cell count (×10^9/L)")
    rbc: float = Field(..., gt=0, le=10, description="Red Blood Cell count (×10^12/L)")
    hemoglobin: float = Field(..., gt=0, le=25, description="Hemoglobin (g/dL)")
    platelets: float = Field(..., gt=0, le=1000, description="Platelet count (×10^9/L)")
    mcv: float = Field(..., gt=50, le=150, description="Mean Corpuscular Volume (fL)")

class HistoricalCBCData(BaseModel):
    timestamp: str = Field(..., description="Timestamp in YYYY-MM-DD format")
    cbc_data: CBCData

class PredictionRequest(BaseModel):
    patient_id: Optional[str] = Field(None, description="Patient identifier")
    age: int = Field(..., ge=0, le=150, description="Patient age in years")
    current_cbc: CBCData = Field(..., description="Current CBC values")
    historical_data: Optional[List[HistoricalCBCData]] = Field(None, description="Historical CBC data for trend analysis")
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

class PredictionResponse(BaseModel):
    patient_id: Optional[str] = Field(None, description="Patient identifier")
    timestamp: str = Field(..., description="Prediction timestamp")
    final_risk_score: float = Field(..., ge=0, le=1, description="Final risk score (0-1)")
    risk_level: str = Field(..., description="Risk level (Low/Medium/High)")
    interpretation: str = Field(..., description="Risk interpretation")
    component_scores: ComponentScores = Field(..., description="Breakdown of component scores")
    explanation: RiskExplanation = Field(..., description="Detailed explanation of risk factors")
    recommendations: List[str] = Field(..., description="Clinical recommendations")
    processing_time_ms: float = Field(..., description="Processing time in milliseconds")

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Hematological Risk Prediction API",
        "version": "1.0.0",
        "endpoints": {
            "/predict": "POST - Get risk prediction from CBC data and clinical notes",
            "/health": "GET - Check API health status",
            "/docs": "GET - Interactive API documentation"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    if risk_calculator is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Risk calculator not initialized"
        )
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "models_loaded": True
    }

def validate_historical_data(historical_data: List[HistoricalCBCData]) -> pd.DataFrame:
    """Convert and validate historical CBC data"""
    if not historical_data:
        return None
    
    try:
        records = []
        for hist in historical_data:
            record = {
                'PatientID': 'TEMP_PATIENT',
                'Timestamp': hist.timestamp,
                'WBC': hist.cbc_data.wbc,
                'RBC': hist.cbc_data.rbc,
                'Hemoglobin': hist.cbc_data.hemoglobin,
                'Platelets': hist.cbc_data.platelets,
                'MCV': hist.cbc_data.mcv,
                'Age': 0  # Will be updated later
            }
            records.append(record)
        
        df = pd.DataFrame(records)
        # Sort by timestamp
        df['Timestamp'] = pd.to_datetime(df['Timestamp'])
        df = df.sort_values('Timestamp')
        
        return df
    except Exception as e:
        logger.error(f"Error validating historical data: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid historical data format: {str(e)}"
        )

def create_current_cbc_df(request: PredictionRequest) -> pd.DataFrame:
    """Create DataFrame for current CBC data"""
    return pd.DataFrame({
        'PatientID': [request.patient_id or 'UNKNOWN'],
        'Timestamp': [datetime.now().strftime('%Y-%m-%d')],
        'WBC': [request.current_cbc.wbc],
        'RBC': [request.current_cbc.rbc],
        'Hemoglobin': [request.current_cbc.hemoglobin],
        'Platelets': [request.current_cbc.platelets],
        'MCV': [request.current_cbc.mcv],
        'Age': [request.age]
    })

def create_doctor_notes_df(request: PredictionRequest) -> pd.DataFrame:
    """Create DataFrame for doctor notes"""
    if not request.clinical_notes:
        return None
    
    return pd.DataFrame({
        'PatientID': [request.patient_id or 'UNKNOWN'],
        'Timestamp': [datetime.now().strftime('%Y-%m-%d')],
        'DoctorNote': [request.clinical_notes]
    })

def determine_confidence_level(component_scores: ComponentScores) -> str:
    """Determine confidence level based on component scores"""
    # High confidence if all components have consistent scores
    scores = [component_scores.ml_prediction, component_scores.trend_analysis, component_scores.symptom_analysis]
    non_zero_scores = [s for s in scores if s > 0]
    
    if len(non_zero_scores) == 0:
        return "Low"
    
    score_variance = np.var(non_zero_scores) if len(non_zero_scores) > 1 else 0
    
    if score_variance < 0.1 and len(non_zero_scores) >= 2:
        return "High"
    elif score_variance < 0.2:
        return "Medium"
    else:
        return "Low"

@app.post("/predict", response_model=PredictionResponse)
async def predict_risk(request: PredictionRequest):
    """
    Predict hematological risk using CBC data, trend analysis, and symptom extraction
    
    - **patient_id**: Optional patient identifier
    - **age**: Patient age in years
    - **current_cbc**: Current CBC laboratory values
    - **historical_data**: Optional historical CBC data for trend analysis
    - **clinical_notes**: Optional doctor's clinical notes for symptom extraction
    """
    start_time = datetime.now()
    
    # Check if risk calculator is available
    if risk_calculator is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Risk prediction service is not available"
        )
    
    try:
        # Prepare data
        current_df = create_current_cbc_df(request)
        historical_df = validate_historical_data(request.historical_data) if request.historical_data else None
        notes_df = create_doctor_notes_df(request)
        
        # Update age in historical data
        if historical_df is not None:
            historical_df['Age'] = request.age
        
        # Calculate risk
        risk_result = risk_calculator.calculate_final_risk_score(
            current_df, historical_df, notes_df
        )
        
        # Extract detailed analysis
        detailed_analysis = risk_result['detailed_analysis']
        
        # Build explanation
        main_factors = []
        if detailed_analysis['trend_analysis'] and detailed_analysis['trend_analysis']['has_concerning_trends']:
            main_factors.append("Concerning CBC trends detected")
        
        if detailed_analysis['symptom_analysis'] and detailed_analysis['symptom_analysis']['total_score'] > 0:
            main_factors.append("Clinical symptoms present")
        
        if detailed_analysis['base_prediction'] == 'High':
            main_factors.append("High-risk CBC values")
        
        if not main_factors:
            main_factors.append("Normal CBC profile with no concerning trends or symptoms")
        
        # Get detailed explanations
        trend_details = None
        if detailed_analysis['trend_analysis'] and detailed_analysis['trend_analysis']['has_concerning_trends']:
            from trend_detection import TrendDetector
            temp_detector = TrendDetector()
            trend_details = temp_detector.get_trend_summary(detailed_analysis['trend_analysis'])
        
        symptom_details = None
        if detailed_analysis['symptom_analysis'] and detailed_analysis['symptom_analysis']['total_score'] > 0:
            symptom_details = detailed_analysis['symptom_analysis']['summary']
        
        # Create component scores
        component_scores = ComponentScores(
            ml_prediction=risk_result['component_scores']['ml_prediction'],
            trend_analysis=risk_result['component_scores']['trend_analysis'],
            symptom_analysis=risk_result['component_scores']['symptom_analysis']
        )
        
        # Determine confidence level
        confidence_level = determine_confidence_level(component_scores)
        
        # Create explanation
        explanation = RiskExplanation(
            main_factors=main_factors,
            trend_details=trend_details,
            symptom_details=symptom_details,
            confidence_level=confidence_level
        )
        
        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds() * 1000
        
        # Create response
        response = PredictionResponse(
            patient_id=request.patient_id,
            timestamp=datetime.now().isoformat(),
            final_risk_score=risk_result['final_risk_score'],
            risk_level=risk_result['risk_level'],
            interpretation=risk_result['risk_interpretation'],
            component_scores=component_scores,
            explanation=explanation,
            recommendations=risk_result['recommendations'],
            processing_time_ms=round(processing_time, 2)
        )
        
        logger.info(f"Risk prediction completed for patient {request.patient_id or 'UNKNOWN'}: "
                   f"Score={risk_result['final_risk_score']:.3f}, Level={risk_result['risk_level']}")
        
        return response
        
    except Exception as e:
        logger.error(f"Error during risk prediction: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error during risk prediction: {str(e)}"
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
        "historical_data": [
            {
                "timestamp": "2024-01-01",
                "cbc_data": {
                    "wbc": 6.2,
                    "rbc": 4.5,
                    "hemoglobin": 13.5,
                    "platelets": 220,
                    "mcv": 89
                }
            },
            {
                "timestamp": "2024-02-01",
                "cbc_data": {
                    "wbc": 7.8,
                    "rbc": 4.3,
                    "hemoglobin": 13.0,
                    "platelets": 200,
                    "mcv": 88
                }
            }
        ],
        "clinical_notes": "Patient reports moderate fatigue and some bruising on arms. No recent infections. Overall condition stable but concerning."
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
