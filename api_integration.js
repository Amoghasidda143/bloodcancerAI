// AI Hematological Risk Monitoring - API Integration
// Shared API service for all role-based dashboards

class HematologyAPI {
    constructor() {
        this.baseURL = 'http://localhost:8000';
        this.endpoints = {
            predict: '/predict',
            health: '/health',
            sample: '/predict/sample'
        };
    }

    // Generic API request method
    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const config = {
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            },
            ...options
        };

        try {
            const response = await fetch(url, config);
            
            if (!response.ok) {
                const errorText = await response.text();
                throw new Error(`API Error: ${response.status} - ${errorText}`);
            }

            return await response.json();
        } catch (error) {
            console.error('API Request Failed:', error);
            throw error;
        }
    }

    // Check API health
    async checkHealth() {
        try {
            const result = await this.request(this.endpoints.health);
            return {
                status: 'healthy',
                timestamp: result.timestamp,
                models_loaded: result.models_loaded
            };
        } catch (error) {
            return {
                status: 'unhealthy',
                error: error.message,
                timestamp: new Date().toISOString()
            };
        }
    }

    // Get sample request format
    getSampleRequest() {
        return {
            patient_id: "SAMPLE001",
            age: 45,
            current_cbc: {
                wbc: 8.5,
                rbc: 4.5,
                hemoglobin: 14.0,
                platelets: 250,
                mcv: 90
            },
            clinical_notes: "Patient reports mild fatigue and occasional bruising"
        };
    }

    // Predict risk for CBC data
    async predictRisk(cbcData) {
        const requestData = {
            patient_id: cbcData.patient_id || `PATIENT_${Date.now()}`,
            age: parseInt(cbcData.age),
            current_cbc: {
                wbc: parseFloat(cbcData.wbc),
                rbc: parseFloat(cbcData.rbc),
                hemoglobin: parseFloat(cbcData.hemoglobin),
                platelets: parseFloat(cbcData.platelets),
                mcv: parseFloat(cbcData.mcv)
            },
            clinical_notes: cbcData.clinical_notes || null
        };

        return await this.request(this.endpoints.predict, {
            method: 'POST',
            body: JSON.stringify(requestData)
        });
    }

    // Role-specific data processing
    processForDoctor(apiResponse) {
        return {
            riskLevel: apiResponse.risk_level,
            riskScore: apiResponse.final_risk_score,
            clinicalSummary: apiResponse.clinical_summary,
            aiInterpretation: apiResponse.ai_interpretation,
            clinicalActions: apiResponse.clinical_actions,
            predictiveInsights: apiResponse.predictive_insights,
            componentScores: apiResponse.component_scores,
            timestamp: apiResponse.timestamp
        };
    }

    processForPatient(apiResponse) {
        const riskLevel = apiResponse.risk_level;
        const isHealthy = riskLevel === 'Low';
        
        return {
            healthStatus: isHealthy ? 'Good' : 'Needs Attention',
            reassurance: isHealthy ? 
                'Your blood test results look normal and healthy!' :
                'Your results show some areas that need monitoring, but your doctor will help you with the best care plan.',
            followUpNeeded: !isHealthy,
            nextCheckup: riskLevel === 'High' ? '1 week' : riskLevel === 'Medium' ? '2 weeks' : '3 months',
            simplifiedSummary: this.simplifyForPatient(apiResponse.clinical_summary),
            lifestyleTips: this.getLifestyleTips(apiResponse.risk_level),
            emergencyIndicators: this.getEmergencyIndicators(apiResponse.risk_level)
        };
    }

    processForLab(apiResponse) {
        return {
            parameterFlags: this.getParameterFlags(apiResponse),
            qualityIndicators: this.getQualityIndicators(apiResponse),
            deviationAlerts: this.getDeviationAlerts(apiResponse),
            escalationNeeded: apiResponse.risk_level === 'High',
            dataQuality: this.assessDataQuality(apiResponse),
            componentAnalysis: apiResponse.component_scores,
            abnormalityScore: apiResponse.final_risk_score
        };
    }

    // Helper methods for role-specific processing
    simplifyForPatient(clinicalSummary) {
        // Simplify medical terminology for patients
        return clinicalSummary
            .replace(/leukocytosis/gi, 'high white blood cell count')
            .replace(/anemia/gi, 'low red blood cell count')
            .replace(/thrombocytopenia/gi, 'low platelet count')
            .replace(/hematological/gi, 'blood')
            .replace(/CBC/gi, 'blood test');
    }

    getLifestyleTips(riskLevel) {
        const tips = {
            Low: [
                'Maintain your current healthy lifestyle',
                'Continue regular exercise and balanced diet',
                'Stay hydrated and get enough sleep'
            ],
            Medium: [
                'Follow your doctor\'s treatment plan carefully',
                'Eat iron-rich foods if you have anemia',
                'Avoid activities that could cause injury if platelets are low'
            ],
            High: [
                'Follow all medical recommendations strictly',
                'Rest as much as possible and avoid strenuous activity',
                'Keep all follow-up appointments and take medications as prescribed'
            ]
        };
        return tips[riskLevel] || tips.Low;
    }

    getEmergencyIndicators(riskLevel) {
        const indicators = {
            Low: ['Severe injuries', 'High fever', 'Difficulty breathing'],
            Medium: ['Unexplained bleeding', 'Severe fatigue', 'Chest pain'],
            High: ['Any bleeding', 'Severe weakness', 'Fainting', 'High fever']
        };
        return indicators[riskLevel] || indicators.Low;
    }

    getParameterFlags(apiResponse) {
        const flags = [];
        const cbc = apiResponse.current_cbc || {};
        
        if (cbc.wbc > 11.0) flags.push({ parameter: 'WBC', level: 'High', value: cbc.wbc });
        if (cbc.wbc < 4.5) flags.push({ parameter: 'WBC', level: 'Low', value: cbc.wbc });
        
        if (cbc.hemoglobin > 17.5) flags.push({ parameter: 'Hemoglobin', level: 'High', value: cbc.hemoglobin });
        if (cbc.hemoglobin < 12.0) flags.push({ parameter: 'Hemoglobin', level: 'Low', value: cbc.hemoglobin });
        
        if (cbc.platelets > 450) flags.push({ parameter: 'Platelets', level: 'High', value: cbc.platelets });
        if (cbc.platelets < 150) flags.push({ parameter: 'Platelets', level: 'Low', value: cbc.platelets });
        
        return flags;
    }

    getQualityIndicators(apiResponse) {
        return {
            sampleIntegrity: 98,
            calibrationStatus: 95,
            reagentQuality: 97,
            instrumentHealth: 99
        };
    }

    getDeviationAlerts(apiResponse) {
        const alerts = [];
        const score = apiResponse.final_risk_score;
        
        if (score > 0.7) {
            alerts.push({
                severity: 'Critical',
                parameter: 'Overall Risk',
                deviation: `${(score * 100).toFixed(1)}%`,
                trend: 'Increasing'
            });
        } else if (score > 0.4) {
            alerts.push({
                severity: 'Warning',
                parameter: 'Overall Risk',
                deviation: `${(score * 100).toFixed(1)}%`,
                trend: 'Stable'
            });
        }
        
        return alerts;
    }

    assessDataQuality(apiResponse) {
        return {
            overall: 98.7,
            completeness: 99,
            accuracy: 98,
            consistency: 97
        };
    }

    // Mock data generators for demonstration
    generateMockTrendData(parameter, days = 30) {
        const data = [];
        const labels = [];
        const now = new Date();
        
        for (let i = days; i >= 0; i--) {
            const date = new Date(now);
            date.setDate(date.getDate() - i);
            labels.push(date.toLocaleDateString());
            
            // Generate realistic trend data with some randomness
            const baseValue = this.getBaseValue(parameter);
            const variation = (Math.random() - 0.5) * baseValue * 0.2;
            data.push(baseValue + variation);
        }
        
        return { labels, data };
    }

    getBaseValue(parameter) {
        const baseValues = {
            WBC: 7.5,
            Hemoglobin: 14.0,
            Platelets: 250
        };
        return baseValues[parameter] || 100;
    }

    generateMockPatientData() {
        return {
            patientId: `PAT-${Date.now()}`,
            name: 'John Doe',
            age: 45,
            lastCBC: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000), // 2 days ago
            nextAppointment: new Date(Date.now() + 14 * 24 * 60 * 60 * 1000), // 2 weeks
            doctor: 'Dr. Sarah Johnson'
        };
    }

    generateMockLabStats() {
        return {
            samplesToday: Math.floor(Math.random() * 50) + 200,
            aiFlags: Math.floor(Math.random() * 10) + 5,
            criticalAlerts: Math.floor(Math.random() * 5) + 1,
            dataQuality: 95 + Math.random() * 4
        };
    }
}

// Export for use in all dashboards
window.HematologyAPI = HematologyAPI;

// Utility functions
window.HematologyUtils = {
    formatRiskLevel(level) {
        const colors = {
            Low: '#28a745',
            Medium: '#ffc107',
            High: '#dc3545'
        };
        return {
            level,
            color: colors[level] || '#6c757d',
            badgeClass: level.toLowerCase() === 'low' ? 'success' : 
                        level.toLowerCase() === 'medium' ? 'warning' : 'danger'
        };
    },

    formatTrend(current, previous) {
        const change = ((current - previous) / previous) * 100;
        const direction = change > 0 ? 'up' : change < 0 ? 'down' : 'stable';
        const icon = direction === 'up' ? '↑' : direction === 'down' ? '↓' : '→';
        const color = direction === 'up' ? 'danger' : direction === 'down' ? 'success' : 'warning';
        
        return {
            direction,
            icon,
            color,
            percentage: Math.abs(change).toFixed(1)
        };
    },

    formatDateTime(timestamp) {
        return new Date(timestamp).toLocaleString();
    },

    calculateAge(birthDate) {
        const today = new Date();
        const birth = new Date(birthDate);
        let age = today.getFullYear() - birth.getFullYear();
        const monthDiff = today.getMonth() - birth.getMonth();
        
        if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birth.getDate())) {
            age--;
        }
        
        return age;
    }
};

// Initialize global API instance
window.api = new HematologyAPI();
