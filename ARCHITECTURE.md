# **Architecture Overview**

This document serves as a critical, living template designed to equip agents with a rapid and comprehensive understanding of the codebase's architecture, enabling efficient navigation and effective contribution from day one. Update this document as the codebase evolves.

## **1\. Project Structure**

This section provides a high-level overview of the project's directory and file structure, categorised by architectural layer or major functional area.

\[Project Root\]/
├── src/ \# Main source code for backend services (Python)
│ ├── api/ \# FastAPI routers, endpoints, and controllers
│ ├── core/ \# Core configuration, security, and environment settings
│ ├── services/ \# Business logic, AI integration (Gemini), and external calls
│ ├── models/ \# Pydantic schemas and database models (ORM)
│ └── utils/ \# Backend utility functions
├── tests/ \# Backend unit and integration tests (Pytest)
├── requirements.txt \# Python dependencies
├── Dockerfile \# Dockerfile for backend deployment on Google Cloud
├── docs/ \# Project documentation (Requirements, System Prompts)
└── ARCHITECTURE.md \# This document

## **2\. High-Level System Diagram**

Data flow from the user interaction on their Apple device down to the AI generation and persistent storage.

```mermaid
graph LR
    User([User]) <--> App["iOS / macOS Native App (SwiftUI)"]
    App <--> Backend["FastAPI Backend"]
    Backend <--> DB[("Cloud SQL (PostgreSQL)")]
    Backend --> Gemini["Google Gemini API"]
```

## **3\. Core Components**

### **3.1. Frontend**

* **Name:** FreshHabits Native App  
* **Description:** The primary user interface for users to track their progress, register habits, and manage their nicotine craving using the SOS Button. It relies heavily on local-first offline storage.  
* **Technologies:** Swift, SwiftUI, SwiftData (for local persistence).  
* **Deployment:** Apple App Store (iOS) and Mac App Store (macOS).

### **3.2. Backend Services**

#### **3.2.1. FreshHabits Core API**

* **Name:** Core API Service  
* **Description:** Handles user authentication bridging, synchronizes data between the local SwiftData and the primary cloud database, and constructs dynamic prompts to request personalized gamification challenges.  
* **Technologies:** Python 3.10+, FastAPI, Pydantic, SQLAlchemy.  
* **Deployment:** Google Cloud Run (Fully managed serverless container deployment).

## **4\. Data Stores**

### **4.1. Primary Database**

* **Name:** Main Transactional Database  
* **Type:** PostgreSQL (Google Cloud SQL)  
* **Purpose:** Securely persists synced user profiles, their habit catalogs, and their entire event log (victories and relapses) to ensure multi-device synchronization and data recovery.  
* **Key Schemas/Collections:** users, habits, event\_logs.

### **4.2. Client-Side Store**

* **Name:** Local App Store  
* **Type:** SwiftData (Local SQLite abstraction)  
* **Purpose:** Ensures the application is functional and blazing fast offline. Syncs in the background with the primary database when internet connection is available.

## **5\. External Integrations / APIs**

* **Service Name 1:** Google Gemini API  
  * **Purpose:** Analyzes user context and habits to dynamically generate tailored, short-term healthy distraction challenges when the user hits the SOS button.  
  * **Integration Method:** REST API via backend (FastAPI).  
* **Service Name 2:** Sign in with Apple (Apple ID)  
  * **Purpose:** Privacy-focused user authentication and onboarding.  
  * **Integration Method:** Native iOS SDK / JWT Token validation in the backend.

## **6\. Deployment & Infrastructure**

* **Cloud Provider:** Google Cloud Platform (GCP)  
* **Key Services Used:** \* Cloud Run (Containerized execution of FastAPI)  
  * Cloud SQL (Managed PostgreSQL for database)  
  * Secret Manager (For secure storage of Gemini API keys and DB credentials)  
* **CI/CD Pipeline:** GitHub Actions (Automated testing and container deployment to GCP Artifact Registry).  
* **Monitoring & Logging:** Google Cloud Logging (Stackdriver) to track backend errors and API latencies.

## **7\. Security Considerations**

* **Authentication:** JWT (JSON Web Tokens) issued after validating Apple/Email credentials.  
* **Authorization:** API endpoints secure individual user data ensuring users can only read/write their own userId rows.  
* **Data Encryption:** TLS 1.3 in transit. AES-256 at rest (managed natively by Google Cloud and Apple hardware).  
* **Key Security Tools/Practices:** Gemini API Key is *never* shipped with the frontend application; all AI interactions are proxied securely through the FastAPI backend.

## **8\. Development & Testing Environment**

* **Local Setup Instructions:** Standard Docker Compose setup for spinning up the FastAPI environment and PostgreSQL database locally.  
* **Testing Frameworks:** XCTest (Frontend), Pytest (Backend).  
* **Code Quality Tools:** SwiftLint (Frontend), Ruff / Black (Backend).

## **9\. Future Considerations / Roadmap**

* Migrate generic habit icons to custom generative AI icons based on user inputs.  
* Implement real-time social leaderboards (would require evaluating Google Cloud Pub/Sub or Redis).  
* Expand to watchOS for rapid wrist-tap SOS generation.

## **10\. Project Identification**

* **Project Name:** FreshHabits  
* **Repository URL:** \[To be defined\]  
* **Primary Contact/Team:** \[Lead Developer Name\]  
* **Date of Last Update:** 2026-06-01

## **11\. Glossary / Acronyms**

* **MVVM:** Model-View-ViewModel (UI architectural pattern).  
* **SOS Challenge:** A 3 to 5-minute task generated by AI to distract the user from an acute nicotine craving.  
* **EventLog:** A database record of either a user avoiding smoking (victory) or having a relapse.