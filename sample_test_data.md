# CBC Risk Prediction System - Sample Test Data

## 📋 Test Scenarios

Here are comprehensive test cases covering different risk levels and clinical scenarios to validate the AI-powered CBC Risk Prediction System.

---

## 🟢 LOW RISK SCENARIOS

### Test Case 1: Healthy Young Adult
```json
{
  "patient_id": "LOW_001",
  "age": 28,
  "current_cbc": {
    "wbc": 5.8,
    "rbc": 5.1,
    "hemoglobin": 15.2,
    "platelets": 310,
    "mcv": 91
  },
  "clinical_notes": "Patient reports excellent health and energy levels. Very active lifestyle. No bruising, infections, or health concerns. Routine check-up shows all normal."
}
```
**Expected Result**: Low Risk (0.0-0.4)

---

### Test Case 2: Healthy Middle-Aged Adult
```json
{
  "patient_id": "LOW_002",
  "age": 42,
  "current_cbc": {
    "wbc": 6.2,
    "rbc": 4.8,
    "hemoglobin": 14.5,
    "platelets": 280,
    "mcv": 89
  },
  "clinical_notes": "Healthy appearance, active lifestyle. No complaints. Physical exam unremarkable. All values within normal ranges."
}
```
**Expected Result**: Low Risk (0.0-0.4)

---

## 🟡 MEDIUM RISK SCENARIOS

### Test Case 3: Borderline CBC with Mild Symptoms
```json
{
  "patient_id": "MED_001",
  "age": 45,
  "current_cbc": {
    "wbc": 7.8,
    "rbc": 4.3,
    "hemoglobin": 12.8,
    "platelets": 180,
    "mcv": 87
  },
  "clinical_notes": "Patient reports moderate fatigue affecting work performance. Some minor bruising noticed on arms. No recent infections. Overall condition stable but concerning."
}
```
**Expected Result**: Medium Risk (0.4-0.7)

---

### Test Case 4: Slightly Abnormal CBC
```json
{
  "patient_id": "MED_002",
  "age": 52,
  "current_cbc": {
    "wbc": 9.5,
    "rbc": 4.0,
    "hemoglobin": 12.0,
    "platelets": 160,
    "mcv": 85
  },
  "clinical_notes": "Mild tiredness reported. No significant bruising or infections. Some CBC values slightly outside normal range."
}
```
**Expected Result**: Medium Risk (0.4-0.7)

---

### Test Case 5: Recovering Patient
```json
{
  "patient_id": "MED_003",
  "age": 38,
  "current_cbc": {
    "wbc": 6.2,
    "rbc": 4.6,
    "hemoglobin": 13.8,
    "platelets": 240,
    "mcv": 89
  },
  "clinical_notes": "Patient showing significant improvement. Mild fatigue remains but much better than before. Bruising mostly resolved. No recent infections. Treatment appears effective."
}
```
**Expected Result**: Medium Risk (0.4-0.7)

---

## 🔴 HIGH RISK SCENARIOS

### Test Case 6: Critical CBC Values
```json
{
  "patient_id": "HIGH_001",
  "age": 65,
  "current_cbc": {
    "wbc": 15.2,
    "rbc": 3.2,
    "hemoglobin": 9.5,
    "platelets": 80,
    "mcv": 75
  },
  "clinical_notes": "Patient presents with extreme fatigue preventing daily activities. Extensive severe bruising covering entire body. Multiple recurrent infections requiring hospitalization. Critical condition."
}
```
**Expected Result**: High Risk (0.7-1.0)

---

### Test Case 7: Severe Anemia
```json
{
  "patient_id": "HIGH_002",
  "age": 58,
  "current_cbc": {
    "wbc": 12.5,
    "rbc": 3.5,
    "hemoglobin": 10.2,
    "platelets": 120,
    "mcv": 78
  },
  "clinical_notes": "Severe fatigue and weakness. Multiple unexplained bruises. Recent respiratory infection. Pale appearance. Requires immediate medical attention."
}
```
**Expected Result**: High Risk (0.7-1.0)

---

### Test Case 8: Multiple Risk Factors
```json
{
  "patient_id": "HIGH_003",
  "age": 72,
  "current_cbc": {
    "wbc": 13.8,
    "rbc": 3.8,
    "hemoglobin": 11.0,
    "platelets": 100,
    "mcv": 82
  },
  "clinical_notes": "Elderly patient with significant fatigue, extensive bruising, and recent UTI requiring antibiotics. Multiple concerning symptoms present."
}
```
**Expected Result**: High Risk (0.7-1.0)

---

## 🧪 EDGE CASE SCENARIOS

### Test Case 9: Borderline Values
```json
{
  "patient_id": "EDGE_001",
  "age": 35,
  "current_cbc": {
    "wbc": 11.0,
    "rbc": 4.0,
    "hemoglobin": 12.1,
    "platelets": 150,
    "mcv": 100
  },
  "clinical_notes": "Values at clinical decision points. Mild symptoms reported. Requires careful monitoring."
}
```
**Expected Result**: Medium Risk (borderline)

---

### Test Case 10: No Clinical Notes
```json
{
  "patient_id": "EDGE_002",
  "age": 40,
  "current_cbc": {
    "wbc": 8.0,
    "rbc": 4.5,
    "hemoglobin": 13.5,
    "platelets": 200,
    "mcv": 88
  },
  "clinical_notes": ""
}
```
**Expected Result**: Risk based purely on CBC values

---

## 📊 QUICK COPY-PASTE TEST DATA

### For Immediate Testing (copy and paste):

**Low Risk Test:**
```json
{"patient_id": "QUICK_LOW", "age": 30, "current_cbc": {"wbc": 5.8, "rbc": 5.1, "hemoglobin": 15.2, "platelets": 310, "mcv": 91}, "clinical_notes": "Healthy and active, no symptoms"}
```

**Medium Risk Test:**
```json
{"patient_id": "QUICK_MED", "age": 45, "current_cbc": {"wbc": 7.8, "rbc": 4.3, "hemoglobin": 12.8, "platelets": 180, "mcv": 87}, "clinical_notes": "Moderate fatigue and some bruising"}
```

**High Risk Test:**
```json
{"patient_id": "QUICK_HIGH", "age": 65, "current_cbc": {"wbc": 15.2, "rbc": 3.2, "hemoglobin": 9.5, "platelets": 80, "mcv": 75}, "clinical_notes": "Severe fatigue, extensive bruising, multiple infections"}
```

---

## 🔬 NORMAL CBC REFERENCE RANGES

For context, here are typical normal CBC ranges:

### WBC (White Blood Cells)
- **Normal**: 4.5 - 11.0 ×10⁹/L
- **High Risk**: >11.0 or <4.5

### RBC (Red Blood Cells)
- **Men**: 4.5 - 5.5 ×10¹²/L
- **Women**: 4.0 - 5.0 ×10¹²/L
- **High Risk**: Outside normal range

### Hemoglobin
- **Men**: 13.5 - 17.5 g/dL
- **Women**: 12.0 - 15.5 g/dL
- **High Risk**: Below normal range

### Platelets
- **Normal**: 150 - 450 ×10⁹/L
- **High Risk**: <150 or >450

### MCV (Mean Corpuscular Volume)
- **Normal**: 80 - 100 fL
- **High Risk**: Outside normal range

---

## 🎯 TESTING STRATEGY

### Step 1: Test API Connection
1. Open `index.html` in browser
2. Use any test case above
3. Verify API responds correctly

### Step 2: Validate Risk Levels
1. Test low, medium, and high risk scenarios
2. Verify risk scores are in correct ranges
3. Check color coding and alerts work

### Step 3: Test UI Components
1. Verify form validation works
2. Check loading states and animations
3. Test chart visualization
4. Verify responsive design

### Step 4: Edge Case Testing
1. Test with missing clinical notes
2. Test with extreme values
3. Test with special characters in notes
4. Verify error handling

---

## 📱 MOBILE TESTING

Test these scenarios on mobile devices to ensure responsive design works correctly:

- **Small Screen**: iPhone SE (320px width)
- **Medium Screen**: iPhone 12 (390px width)  
- **Large Screen**: iPhone 12 Pro Max (428px width)
- **Tablet**: iPad (768px width)

---

## 🐛 TROUBLESHOOTING

### If API Doesn't Respond:
1. Check that `simple_api_app.py` is running
2. Verify browser console for errors
3. Check network connectivity
4. Try refreshing the page

### If Results Don't Display:
1. Open browser developer tools (F12)
2. Check console for JavaScript errors
3. Verify API response in Network tab
4. Check that all HTML elements exist

### If Risk Scores Seem Wrong:
1. Verify CBC values are within expected ranges
2. Check clinical notes for symptom keywords
3. Review risk calculation logic
4. Test with known good/bad scenarios

---

## 📈 EXPECTED OUTCOMES

### Low Risk Tests Should Show:
- Green color scheme
- "Low Risk" badge
- Score 0.0-0.4
- Routine monitoring recommendations
- No high-risk alert

### Medium Risk Tests Should Show:
- Yellow/Orange color scheme  
- "Medium Risk" badge
- Score 0.4-0.7
- Increased monitoring recommendations
- Component factor breakdown

### High Risk Tests Should Show:
- Red color scheme
- "High Risk" badge
- Score 0.7-1.0
- Immediate attention recommendations
- Prominent alert box
- All risk factors displayed

---

**🎉 Ready for comprehensive testing!**
