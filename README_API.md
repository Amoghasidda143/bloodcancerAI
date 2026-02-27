# Hematological Risk Prediction API

## Overview

This FastAPI application provides AI-powered risk assessment for hematological conditions using CBC data, trend analysis, and symptom extraction from clinical notes.

## Features

- **ML Prediction**: Random Forest model trained on CBC data
- **Trend Analysis**: Longitudinal analysis of CBC values over time
- **Symptom Extraction**: NLP processing of clinical notes for fatigue, bruising, and infections
- **Unified Risk Score**: Combined 0-1 risk score with detailed explanations
- **Clinical Recommendations**: Actionable recommendations based on risk level

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Ensure all model files are present:
   - `final_enhanced_model.pkl`
   - `cbc_data.csv`
   - `doctor_notes.csv`

## Running the API

### Development Mode
```bash
python api_app.py
```

### Production Mode
```bash
uvicorn api_app:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

## API Endpoints

### 1. Health Check
```
GET /health
```

Returns API health status and model availability.

### 2. Risk Prediction
```
POST /predict
```

Accepts CBC data, patient information, and clinical notes to generate comprehensive risk assessment.

### 3. Sample Request Format
```
GET /predict/sample
```

Returns a sample request format for testing.

## Request Format

```json
{
  "patient_id": "PATIENT001",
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
    }
  ],
  "clinical_notes": "Patient reports moderate fatigue and some bruising on arms. No recent infections."
}
```

## Response Format

```json
{
  "patient_id": "PATIENT001",
  "timestamp": "2024-03-01T10:30:00",
  "final_risk_score": 0.440,
  "risk_level": "Medium",
  "interpretation": "Medium risk (score: 0.440) - Patient exhibits moderate risk factors requiring monitoring.",
  "component_scores": {
    "ml_prediction": 0.540,
    "trend_analysis": 0.000,
    "symptom_analysis": 0.850
  },
  "explanation": {
    "main_factors": [
      "Clinical symptoms present"
    ],
    "trend_details": null,
    "symptom_details": "Symptoms detected: fatigue (moderate)",
    "confidence_level": "Medium"
  },
  "recommendations": [
    "Increase monitoring frequency",
    "Consider additional diagnostic tests",
    "Review treatment plan with specialist"
  ],
  "processing_time_ms": 245.67
}
```

## Risk Levels

- **Low (0.0-0.4)**: Routine monitoring recommended
- **Medium (0.4-0.7)**: Close monitoring recommended
- **High (0.7-1.0)**: Immediate medical attention required

## Component Scores

### ML Prediction (50% weight)
- Based on Random Forest analysis of current CBC values
- Incorporates WBC, RBC, Hemoglobin, Platelets, MCV, and Age

### Trend Analysis (30% weight)
- Analyzes historical CBC data for concerning patterns
- Detects progressive deviations in key parameters

### Symptom Analysis (20% weight)
- Extracts clinical symptoms from doctor notes
- Identifies fatigue, bruising, and infections with severity levels

## Testing

Run the comprehensive test suite:
```bash
python test_api.py
```

This will test:
- API health and connectivity
- Sample request processing
- Critical case detection
- Healthy case identification
- Input validation

## Interactive Documentation

Start the API and visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## Error Handling

The API returns appropriate HTTP status codes:
- `200`: Success
- `400`: Invalid input data
- `422`: Validation errors
- `500`: Internal server error
- `503`: Service unavailable (models not loaded)

## Performance

- Typical response time: 200-500ms
- Supports concurrent requests
- Automatic model loading and caching

## Security Considerations

- Input validation on all parameters
- Rate limiting recommended for production
- HTTPS recommended for sensitive data
- No patient data persistence

## Monitoring

The API includes comprehensive logging:
- Request/response logging
- Error tracking
- Performance metrics
- Model prediction confidence

## Integration Examples

### Python
```python
import requests

response = requests.post("http://localhost:8000/predict", json={
    "patient_id": "TEST001",
    "age": 45,
    "current_cbc": {
        "wbc": 8.5,
        "rbc": 4.2,
        "hemoglobin": 12.8,
        "platelets": 180,
        "mcv": 87
    },
    "clinical_notes": "Patient reports moderate fatigue."
})

result = response.json()
print(f"Risk Score: {result['final_risk_score']:.3f}")
print(f"Risk Level: {result['risk_level']}")
```

### cURL
```bash
curl -X POST "http://localhost:8000/predict" \
     -H "Content-Type: application/json" \
     -d '{
       "patient_id": "TEST001",
       "age": 45,
       "current_cbc": {
         "wbc": 8.5,
         "rbc": 4.2,
         "hemoglobin": 12.8,
         "platelets": 180,
         "mcv": 87
       },
       "clinical_notes": "Patient reports moderate fatigue."
     }'
```

## Troubleshooting

### Common Issues

1. **Model loading errors**: Ensure all model files are present and accessible
2. **Validation errors**: Check that all required fields are provided with valid ranges
3. **Connection errors**: Verify the API server is running on the correct port
4. **Slow responses**: Check system resources and model file sizes

### Logs

Check the application logs for detailed error information:
```bash
tail -f /var/log/api_app.log
```

## Support

For issues and questions:
1. Check the API documentation at `/docs`
2. Run the test suite to verify functionality
3. Review the error logs for specific issues
4. Validate input data format and ranges
