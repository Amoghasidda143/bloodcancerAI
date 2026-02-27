// Unified Notification System for Multi-Role Healthcare Dashboard
class NotificationSystem {
    constructor() {
        this.notifications = [];
        this.subscribers = [];
        this.init();
    }

    init() {
        // Initialize notification storage
        this.loadNotifications();
        this.setupRealTimeUpdates();
    }

    // Load existing notifications
    loadNotifications() {
        const stored = localStorage.getItem('healthcare_notifications');
        if (stored) {
            this.notifications = JSON.parse(stored);
        }
    }

    // Save notifications to localStorage
    saveNotifications() {
        localStorage.setItem('healthcare_notifications', JSON.stringify(this.notifications));
    }

    // Create new notification
    createNotification(type, message, fromRole, toRole, patientId = null, urgency = 'normal') {
        const notification = {
            id: Date.now() + Math.random(),
            type: type,
            message: message,
            fromRole: fromRole,
            toRole: toRole,
            patientId: patientId,
            urgency: urgency,
            timestamp: new Date().toISOString(),
            read: false,
            actions: []
        };

        this.notifications.unshift(notification);
        this.saveNotifications();
        this.notifySubscribers(notification);
        this.showRealTimeAlert(notification);

        return notification;
    }

    // Subscribe to notifications
    subscribe(callback) {
        this.subscribers.push(callback);
    }

    // Notify all subscribers
    notifySubscribers(notification) {
        this.subscribers.forEach(callback => callback(notification));
    }

    // Show real-time alert
    showRealTimeAlert(notification) {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${this.getAlertClass(notification.urgency)} alert-dismissible fade show position-fixed`;
        alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; max-width: 400px; animation: slideInRight 0.3s ease-out;';
        
        alertDiv.innerHTML = `
            <div class="d-flex align-items-start">
                <i class="bi ${this.getAlertIcon(notification.type)} me-2"></i>
                <div class="flex-grow-1">
                    <strong>${this.getRoleName(notification.fromRole)} → ${this.getRoleName(notification.toRole)}</strong>
                    <div class="small">${notification.message}</div>
                    ${notification.patientId ? `<div class="small text-muted">Patient: ${notification.patientId}</div>` : ''}
                    <div class="small text-muted">${this.formatTime(notification.timestamp)}</div>
                </div>
                <button type="button" class="btn-close btn-sm" onclick="this.parentElement.parentElement.remove()"></button>
            </div>
        `;

        document.body.appendChild(alertDiv);

        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentElement) {
                alertDiv.remove();
            }
        }, 5000);
    }

    // Get alert class based on urgency
    getAlertClass(urgency) {
        const classes = {
            'emergency': 'danger',
            'urgent': 'warning',
            'normal': 'info',
            'low': 'secondary'
        };
        return classes[urgency] || 'info';
    }

    // Get alert icon based on type
    getAlertIcon(type) {
        const icons = {
            'escalation': 'bi-exclamation-triangle',
            'referral': 'bi-arrow-right-circle',
            'appointment': 'bi-calendar-check',
            'test_result': 'bi-vial',
            'emergency': 'bi-ambulance',
            'message': 'bi-chat-dots',
            'quality': 'bi-shield-check'
        };
        return icons[type] || 'bi-info-circle';
    }

    // Get role display name
    getRoleName(role) {
        const names = {
            'doctor': 'Doctor',
            'patient': 'Patient',
            'lab': 'Lab Consultant'
        };
        return names[role] || role;
    }

    // Format timestamp
    formatTime(timestamp) {
        const date = new Date(timestamp);
        const now = new Date();
        const diff = now - date;

        if (diff < 60000) return 'Just now';
        if (diff < 3600000) return `${Math.floor(diff / 60000)} min ago`;
        if (diff < 86400000) return `${Math.floor(diff / 3600000)} hours ago`;
        return date.toLocaleDateString();
    }

    // Get notifications for specific role
    getNotificationsForRole(role) {
        return this.notifications.filter(n => n.toRole === role);
    }

    // Mark notification as read
    markAsRead(notificationId) {
        const notification = this.notifications.find(n => n.id === notificationId);
        if (notification) {
            notification.read = true;
            this.saveNotifications();
        }
    }

    // Clear all notifications for role
    clearNotifications(role) {
        this.notifications = this.notifications.filter(n => n.toRole !== role);
        this.saveNotifications();
    }

    // Setup real-time updates
    setupRealTimeUpdates() {
        // Simulate real-time updates every 30 seconds
        setInterval(() => {
            this.simulateRandomNotification();
        }, 30000);
    }

    // Simulate random notification
    simulateRandomNotification() {
        const types = ['test_result', 'quality', 'escalation'];
        const roles = ['doctor', 'patient', 'lab'];
        const messages = [
            'New test results available for review',
            'Quality check completed successfully',
            'Parameter deviation detected',
            'Patient follow-up required',
            'Lab equipment maintenance needed'
        ];

        const randomType = types[Math.floor(Math.random() * types.length)];
        const randomFrom = roles[Math.floor(Math.random() * roles.length)];
        const randomTo = roles.filter(r => r !== randomFrom)[Math.floor(Math.random() * (roles.length - 1))];
        const randomMessage = messages[Math.floor(Math.random() * messages.length)];

        this.createNotification(randomType, randomMessage, randomFrom, randomTo);
    }
}

// Patient Management System
class PatientManagementSystem {
    constructor() {
        this.patients = this.loadPatients();
        this.init();
    }

    init() {
        this.setupPatientStorage();
    }

    // Load patients from storage
    loadPatients() {
        const stored = localStorage.getItem('healthcare_patients');
        return stored ? JSON.parse(stored) : this.getDefaultPatients();
    }

    // Get default patients
    getDefaultPatients() {
        return [
            {
                id: 'PAT-2024-0456',
                name: 'John Doe',
                age: 45,
                gender: 'Male',
                bloodType: 'O+',
                lastCBC: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
                doctor: 'Dr. Sarah Johnson',
                status: 'stable',
                riskLevel: 'moderate',
                contact: {
                    phone: '(555) 123-4567',
                    email: 'john.doe@email.com'
                },
                medicalHistory: {
                    conditions: ['Hypertension', 'Type 2 Diabetes'],
                    medications: ['Metformin', 'Lisinopril'],
                    allergies: ['Penicillin']
                },
                cbcHistory: [
                    { date: '2024-01-15', wbc: 8.2, rbc: 4.5, hemoglobin: 14.0, platelets: 250, mcv: 90 },
                    { date: '2024-02-15', wbc: 9.1, rbc: 4.4, hemoglobin: 13.5, platelets: 245, mcv: 92 },
                    { date: '2024-03-15', wbc: 10.5, rbc: 4.3, hemoglobin: 12.8, platelets: 240, mcv: 94 },
                    { date: '2024-04-15', wbc: 11.8, rbc: 4.2, hemoglobin: 12.1, platelets: 235, mcv: 96 },
                    { date: '2024-05-15', wbc: 12.1, rbc: 4.1, hemoglobin: 11.5, platelets: 230, mcv: 98 },
                    { date: '2024-06-15', wbc: 12.5, rbc: 4.0, hemoglobin: 11.2, platelets: 282, mcv: 100 }
                ]
            },
            {
                id: 'PAT-2024-0457',
                name: 'Jane Smith',
                age: 32,
                gender: 'Female',
                bloodType: 'A+',
                lastCBC: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000).toISOString(),
                doctor: 'Dr. Michael Chen',
                status: 'critical',
                riskLevel: 'high',
                contact: {
                    phone: '(555) 987-6543',
                    email: 'jane.smith@email.com'
                },
                medicalHistory: {
                    conditions: ['Anemia', 'Asthma'],
                    medications: ['Iron supplements', 'Albuterol'],
                    allergies: ['Sulfa drugs']
                },
                cbcHistory: [
                    { date: '2024-01-15', wbc: 7.5, rbc: 3.8, hemoglobin: 11.8, platelets: 280, mcv: 88 },
                    { date: '2024-02-15', wbc: 7.8, rbc: 3.6, hemoglobin: 11.5, platelets: 275, mcv: 89 },
                    { date: '2024-03-15', wbc: 8.1, rbc: 3.4, hemoglobin: 11.2, platelets: 270, mcv: 90 },
                    { date: '2024-04-15', wbc: 8.5, rbc: 3.2, hemoglobin: 10.8, platelets: 265, mcv: 91 },
                    { date: '2024-05-15', wbc: 9.0, rbc: 3.0, hemoglobin: 10.5, platelets: 260, mcv: 92 },
                    { date: '2024-06-15', wbc: 9.5, rbc: 2.8, hemoglobin: 7.8, platelets: 120, mcv: 93 }
                ]
            },
            {
                id: 'PAT-2024-0458',
                name: 'Robert Johnson',
                age: 58,
                gender: 'Male',
                bloodType: 'B+',
                lastCBC: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000).toISOString(),
                doctor: 'Dr. Emily Davis',
                status: 'stable',
                riskLevel: 'low',
                contact: {
                    phone: '(555) 456-7890',
                    email: 'robert.johnson@email.com'
                },
                medicalHistory: {
                    conditions: ['Arthritis'],
                    medications: ['Ibuprofen'],
                    allergies: ['None']
                },
                cbcHistory: [
                    { date: '2024-01-15', wbc: 6.8, rbc: 4.6, hemoglobin: 15.2, platelets: 290, mcv: 87 },
                    { date: '2024-02-15', wbc: 7.0, rbc: 4.5, hemoglobin: 14.8, platelets: 285, mcv: 88 },
                    { date: '2024-03-15', wbc: 7.2, rbc: 4.4, hemoglobin: 14.5, platelets: 280, mcv: 89 },
                    { date: '2024-04-15', wbc: 7.4, rbc: 4.3, hemoglobin: 14.2, platelets: 275, mcv: 90 },
                    { date: '2024-05-15', wbc: 7.6, rbc: 4.2, hemoglobin: 13.9, platelets: 270, mcv: 91 },
                    { date: '2024-06-15', wbc: 7.8, rbc: 4.1, hemoglobin: 13.6, platelets: 265, mcv: 92 }
                ]
            }
        ];
    }

    // Setup patient storage
    setupPatientStorage() {
        localStorage.setItem('healthcare_patients', JSON.stringify(this.patients));
    }

    // Save patients
    savePatients() {
        localStorage.setItem('healthcare_patients', JSON.stringify(this.patients));
    }

    // Get all patients
    getAllPatients() {
        return this.patients;
    }

    // Get patient by ID
    getPatientById(id) {
        return this.patients.find(p => p.id === id);
    }

    // Add new patient
    addPatient(patientData) {
        const newPatient = {
            id: `PAT-${Date.now()}`,
            ...patientData,
            createdAt: new Date().toISOString(),
            status: 'new',
            riskLevel: 'unknown',
            cbcHistory: []
        };
        
        this.patients.push(newPatient);
        this.savePatients();
        return newPatient;
    }

    // Update patient
    updatePatient(id, updates) {
        const patientIndex = this.patients.findIndex(p => p.id === id);
        if (patientIndex !== -1) {
            this.patients[patientIndex] = { ...this.patients[patientIndex], ...updates };
            this.savePatients();
            return this.patients[patientIndex];
        }
        return null;
    }

    // Delete patient
    deletePatient(id) {
        this.patients = this.patients.filter(p => p.id !== id);
        this.savePatients();
    }

    // Add CBC result to patient history
    addCBCResult(patientId, cbcData) {
        const patient = this.getPatientById(patientId);
        if (patient) {
            const result = {
                date: new Date().toISOString().split('T')[0],
                ...cbcData
            };
            patient.cbcHistory.push(result);
            patient.lastCBC = new Date().toISOString();
            this.savePatients();
            return result;
        }
        return null;
    }

    // Get patients by risk level
    getPatientsByRiskLevel(riskLevel) {
        return this.patients.filter(p => p.riskLevel === riskLevel);
    }

    // Get patients by status
    getPatientsByStatus(status) {
        return this.patients.filter(p => p.status === status);
    }

    // Search patients
    searchPatients(query) {
        const lowerQuery = query.toLowerCase();
        return this.patients.filter(p => 
            p.name.toLowerCase().includes(lowerQuery) ||
            p.id.toLowerCase().includes(lowerQuery) ||
            p.doctor.toLowerCase().includes(lowerQuery)
        );
    }
}

// PDF Export System
class PDFExportSystem {
    constructor() {
        this.init();
    }

    init() {
        // Load jsPDF library (in production, include via CDN)
        this.loadPDFLibrary();
    }

    loadPDFLibrary() {
        // For demo purposes, we'll use a simple HTML-to-PDF approach
        // In production, use jsPDF or similar library
    }

    // Export patient report
    exportPatientReport(patientId) {
        const patient = window.patientSystem.getPatientById(patientId);
        if (!patient) {
            alert('Patient not found');
            return;
        }

        this.generatePatientPDF(patient);
    }

    // Generate patient PDF
    generatePatientPDF(patient) {
        // Create HTML content for PDF
        const htmlContent = this.createPatientReportHTML(patient);
        
        // Create new window for printing
        const printWindow = window.open('', '_blank');
        printWindow.document.write(`
            <!DOCTYPE html>
            <html>
            <head>
                <title>Patient Report - ${patient.name}</title>
                <style>
                    body { font-family: Arial, sans-serif; margin: 20px; }
                    .header { text-align: center; border-bottom: 2px solid #0066cc; padding-bottom: 20px; }
                    .patient-info { margin: 20px 0; }
                    .section { margin: 20px 0; }
                    .cbc-table { width: 100%; border-collapse: collapse; }
                    .cbc-table th, .cbc-table td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                    .cbc-table th { background-color: #f2f2f2; }
                    .footer { margin-top: 40px; text-align: center; font-size: 12px; color: #666; }
                    @media print { body { margin: 10px; } }
                </style>
            </head>
            <body>
                ${htmlContent}
            </body>
            </html>
        `);
        
        printWindow.document.close();
        printWindow.focus();
        
        // Wait for content to load, then print
        setTimeout(() => {
            printWindow.print();
            printWindow.close();
        }, 500);
    }

    // Create patient report HTML
    createPatientReportHTML(patient) {
        const latestCBC = patient.cbcHistory[patient.cbcHistory.length - 1];
        
        return `
            <div class="header">
                <h1>Patient Medical Report</h1>
                <h2>${patient.name} - ${patient.id}</h2>
                <p>Generated on: ${new Date().toLocaleDateString()}</p>
            </div>
            
            <div class="patient-info">
                <h3>Patient Information</h3>
                <p><strong>Name:</strong> ${patient.name}</p>
                <p><strong>Age:</strong> ${patient.age}</p>
                <p><strong>Gender:</strong> ${patient.gender}</p>
                <p><strong>Blood Type:</strong> ${patient.bloodType}</p>
                <p><strong>Doctor:</strong> ${patient.doctor}</p>
                <p><strong>Status:</strong> ${patient.status}</p>
                <p><strong>Risk Level:</strong> ${patient.riskLevel}</p>
            </div>
            
            <div class="section">
                <h3>Contact Information</h3>
                <p><strong>Phone:</strong> ${patient.contact.phone}</p>
                <p><strong>Email:</strong> ${patient.contact.email}</p>
            </div>
            
            <div class="section">
                <h3>Medical History</h3>
                <p><strong>Conditions:</strong> ${patient.medicalHistory.conditions.join(', ')}</p>
                <p><strong>Medications:</strong> ${patient.medicalHistory.medications.join(', ')}</p>
                <p><strong>Allergies:</strong> ${patient.medicalHistory.allergies.join(', ')}</p>
            </div>
            
            <div class="section">
                <h3>Latest CBC Results</h3>
                <table class="cbc-table">
                    <tr>
                        <th>Parameter</th>
                        <th>Value</th>
                        <th>Normal Range</th>
                        <th>Status</th>
                    </tr>
                    <tr>
                        <td>WBC</td>
                        <td>${latestCBC.wbc} ×10⁹/L</td>
                        <td>4.5-11.0</td>
                        <td>${latestCBC.wbc > 11.0 ? 'High' : latestCBC.wbc < 4.5 ? 'Low' : 'Normal'}</td>
                    </tr>
                    <tr>
                        <td>RBC</td>
                        <td>${latestCBC.rbc} ×10¹²/L</td>
                        <td>4.5-5.5</td>
                        <td>${latestCBC.rbc > 5.5 ? 'High' : latestCBC.rbc < 4.5 ? 'Low' : 'Normal'}</td>
                    </tr>
                    <tr>
                        <td>Hemoglobin</td>
                        <td>${latestCBC.hemoglobin} g/dL</td>
                        <td>13.5-17.5</td>
                        <td>${latestCBC.hemoglobin > 17.5 ? 'High' : latestCBC.hemoglobin < 13.5 ? 'Low' : 'Normal'}</td>
                    </tr>
                    <tr>
                        <td>Platelets</td>
                        <td>${latestCBC.platelets} ×10⁹/L</td>
                        <td>150-450</td>
                        <td>${latestCBC.platelets > 450 ? 'High' : latestCBC.platelets < 150 ? 'Low' : 'Normal'}</td>
                    </tr>
                    <tr>
                        <td>MCV</td>
                        <td>${latestCBC.mcv} fL</td>
                        <td>80-100</td>
                        <td>${latestCBC.mcv > 100 ? 'High' : latestCBC.mcv < 80 ? 'Low' : 'Normal'}</td>
                    </tr>
                </table>
            </div>
            
            <div class="section">
                <h3>CBC History</h3>
                <table class="cbc-table">
                    <tr>
                        <th>Date</th>
                        <th>WBC</th>
                        <th>Hemoglobin</th>
                        <th>Platelets</th>
                    </tr>
                    ${patient.cbcHistory.map(cbc => `
                        <tr>
                            <td>${cbc.date}</td>
                            <td>${cbc.wbc}</td>
                            <td>${cbc.hemoglobin}</td>
                            <td>${cbc.platelets}</td>
                        </tr>
                    `).join('')}
                </table>
            </div>
            
            <div class="footer">
                <p>This report was generated by the AI Hematological Risk Monitoring System.</p>
                <p>For medical questions, please consult with the attending physician.</p>
            </div>
        `;
    }

    // Export lab report
    exportLabReport() {
        const patients = window.patientSystem.getAllPatients();
        const htmlContent = this.createLabReportHTML(patients);
        
        const printWindow = window.open('', '_blank');
        printWindow.document.write(`
            <!DOCTYPE html>
            <html>
            <head>
                <title>Lab Analytics Report</title>
                <style>
                    body { font-family: Arial, sans-serif; margin: 20px; }
                    .header { text-align: center; border-bottom: 2px solid #0066cc; padding-bottom: 20px; }
                    .summary { margin: 20px 0; }
                    .patient-list { margin: 20px 0; }
                    .patient-item { margin: 10px 0; padding: 10px; border: 1px solid #ddd; }
                    .footer { margin-top: 40px; text-align: center; font-size: 12px; color: #666; }
                </style>
            </head>
            <body>
                ${htmlContent}
            </body>
            </html>
        `);
        
        printWindow.document.close();
        printWindow.focus();
        
        setTimeout(() => {
            printWindow.print();
            printWindow.close();
        }, 500);
    }

    // Create lab report HTML
    createLabReportHTML(patients) {
        const highRisk = patients.filter(p => p.riskLevel === 'high');
        const moderateRisk = patients.filter(p => p.riskLevel === 'moderate');
        const lowRisk = patients.filter(p => p.riskLevel === 'low');
        
        return `
            <div class="header">
                <h1>Lab Analytics Report</h1>
                <p>Generated on: ${new Date().toLocaleDateString()}</p>
                <p>Total Patients: ${patients.length}</p>
            </div>
            
            <div class="summary">
                <h2>Risk Level Summary</h2>
                <p><strong>High Risk:</strong> ${highRisk.length} patients</p>
                <p><strong>Moderate Risk:</strong> ${moderateRisk.length} patients</p>
                <p><strong>Low Risk:</strong> ${lowRisk.length} patients</p>
            </div>
            
            <div class="patient-list">
                <h2>Patient Details</h2>
                ${patients.map(patient => `
                    <div class="patient-item">
                        <h3>${patient.name} (${patient.id})</h3>
                        <p><strong>Age:</strong> ${patient.age} | <strong>Gender:</strong> ${patient.gender}</p>
                        <p><strong>Doctor:</strong> ${patient.doctor}</p>
                        <p><strong>Risk Level:</strong> ${patient.riskLevel}</p>
                        <p><strong>Last CBC:</strong> ${new Date(patient.lastCBC).toLocaleDateString()}</p>
                        <p><strong>Status:</strong> ${patient.status}</p>
                    </div>
                `).join('')}
            </div>
            
            <div class="footer">
                <p>This report was generated by the AI Hematological Risk Monitoring System.</p>
                <p>For questions, please contact the laboratory director.</p>
            </div>
        `;
    }
}

// Initialize global systems
window.notificationSystem = new NotificationSystem();
window.patientSystem = new PatientManagementSystem();
window.pdfExportSystem = new PDFExportSystem();

// Debug: Log initialization
console.log('Notification System Initialized:', window.notificationSystem);
console.log('Patient System Initialized:', window.patientSystem);
console.log('Default Patients:', window.patientSystem.getAllPatients());

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
`;
document.head.appendChild(style);
