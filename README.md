# Automated KYC Verification Using UiPath 🛡️

An RPA-based KYC verification platform that automates customer document verification using UiPath workflows, FastAPI, MongoDB, and automated email notifications.

The system streamlines the Know Your Customer (KYC) process by integrating frontend uploads, backend validation, document processing workflows, and automated verification notifications into a unified automation pipeline.

---

# 📸 Screenshots

## Manager Input Form

Managers can select customers and choose the required documents for verification.

<p align="center">
  <img src="./screenshots/manager-input.png" width="850"/>
</p>

---

## Automated KYC Request Emails

Customers automatically receive verification request emails with upload instructions.

<div align="center">
  <img src="./screenshots/request-email1.png" width="45%"/>
  <img src="./screenshots/request-email2.png" width="45%"/>
</div>

---

## Customer Login Portal

Customers authenticate using their registered email and customer ID.

<p align="center">
  <img src="./screenshots/customer-login.png" width="600"/>
</p>

---

## Customer Upload Dashboard

Customers can upload the requested KYC documents through the verification portal.

<p align="center">
  <img src="./screenshots/customer-dashboard.png" width="900"/>
</p>

---

## UiPath Workflow Execution

The UiPath workflow continuously monitors uploaded files, validates customer data against MongoDB records, and processes verification requests automatically.

<p align="center">
  <img src="./screenshots/workflow-execution.png" width="900"/>
</p>

---

## Verification Result Emails

  <p align="center">
  <img src="./screenshots/success-email.png" width="300" height="640"/>
  <img src="./screenshots/failure-email.png" width="260" height="460"/>
</p>

---

# ✨ Features

## 🤖 RPA-Based Automation
- Automated KYC verification using UiPath workflows
- Event-driven document processing
- Continuous workflow monitoring
- Batch customer verification support

## 🔐 Authentication System
- Customer login portal
- Customer-specific document verification
- Secure upload handling

## 📄 Multi-Document Verification

Supports verification of:
- Aadhaar Card
- PAN Card
- Passport
- Driving License
- Voter ID
- Bank Passbook
- Ration Card

## 📬 Automated Email Notifications
- KYC request emails
- Verification success emails
- Failure notifications with validation reasons

## 🌐 Full-Stack Integration
- Frontend upload portal
- FastAPI backend
- MongoDB customer database
- UiPath automation workflows

---

# 🛠️ Tech Stack

## Frontend
- HTML
- CSS
- JavaScript

## Backend
- FastAPI
- Python

## Database
- MongoDB

## RPA Automation
- UiPath

## Additional Tools
- SMTP Email Automation

---

# 📂 Project Structure

```bash
  Automated-KYC-Verification-Using-UiPath/
  ├── LICENSE
  ├── backend/
  │   ├── requirements.txt
  │   ├── seed_db.py
  │   ├── .env.example
  │   ├── app/
  │   │   ├── __init__.py
  │   │   ├── auth.py
  │   │   ├── config.py
  │   │   ├── database.py
  │   │   ├── main.py
  │   │   ├── schemas.py
  │   │   └── routes/
  │   │       ├── __init__.py
  │   │       ├── auth_routes.py
  │   │       └── kyc_routes.py
  │   └── frontend/
  │       ├── dashboard.html
  │       ├── index.html
  │       └── style.css
  └── rpa kyc verification/
      ├── entry-points.json
      ├── EventProcessor.xaml
      ├── Main.xaml
      ├── ManagerInput.uiform
      ├── project.json
      ├── project.uiproj
      └── verifyDocs.xaml

```

---

# ⚙️ Workflow Overview

```text
Manager Selects Customers and Documents
                  ↓
Automated KYC Request Emails Sent
                  ↓
Customer Logs into Portal
                  ↓
Customer Uploads Required Documents
                  ↓
Backend Stores Uploaded Files
                  ↓
UiPath Workflow Detects Uploaded Files
                  ↓
Document Verification Processing
                  ↓
Success / Failure Decision
                  ↓
Automated Result Notification Email
```

---

# ▶️ Running the Project

## 1️⃣ Clone Repository

```bash
git clone https://github.com/Swetha-Arul/Automated-KYC-Verification-Using-UiPath.git
```

---

## 2️⃣ Setup Backend

Navigate to backend directory:

```bash
cd backend
```

Create virtual environment:

```bash
python -m venv venv
```

Activate virtual environment:

### Windows

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## 3️⃣ Configure Environment Variables
Configure SMTP credentials and email settings locally before running the UiPath workflows.
Create a `.env` file inside the backend folder 

You can use the provided example configuration files as reference:

```bash
.env.example
```


---

## 4️⃣ Run FastAPI Backend

```bash
uvicorn app.main:app --reload
```

---

## 5️⃣ Run UiPath Workflow

Open the UiPath project and execute:

```bash
Main.xaml
```

using UiPath Studio.

---

# 📌 Highlights

- Full-stack + RPA hybrid architecture
- Automated KYC verification pipeline
- MongoDB-integrated validation
- Continuous workflow monitoring
- Event-driven file processing
- Automated email notification system
- Multi-document verification support

---

# 🤝 Contributing

Contributions are welcome.

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Open a Pull Request

---

# 📄 License

This project is licensed under the MIT License.
