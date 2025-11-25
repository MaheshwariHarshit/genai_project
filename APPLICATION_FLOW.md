# Application Flow Documentation

## Overview

This document explains the complete flow of the **GenAI Performance Management System**, including backend API endpoints, frontend routes, and the execution flow from login to dashboard and employee analysis.

---

## Architecture

### Technology Stack

**Backend:**
- Framework: FastAPI (Python)
- Database: PostgreSQL with SQLAlchemy ORM
- Authentication: JWT tokens
- AI/ML: LLM integration for sentiment analysis, bias detection, and insights

**Frontend:**
- Framework: Angular 15
- UI Library: Angular Material
- Styling: Tailwind CSS 3.4
- Charts: ng2-charts (Chart.js)

---

## Backend API Endpoints

Base URL: `http://localhost:8000/api`

### 1. Authentication (`/api/auth`)

#### `POST /api/auth/login`
**Purpose:** Authenticate user and return JWT access token

**Request Body:**
```json
{
  "username": "manager",
  "password": "password"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

**Flow:**
1. Validates username and password against database
2. Creates JWT token with user role and username
3. Logs login event in audit log
4. Returns access token for subsequent requests

#### `POST /api/auth/create-demo-user`
**Purpose:** Create demo user for testing (username: `manager`, password: `password`)

**Response:**
```json
{
  "ok": true
}
```

---

### 2. Manager Dashboard (`/api/manager`)

#### `GET /api/manager/{manager_id}/overview`
**Purpose:** Get team overview with KPIs, team members, and alerts

**Parameters:**
- `manager_id` (path): Manager identifier (e.g., `demo-manager`)

**Response:**
```json
{
  "team": [
    {
      "employee_id": "E001",
      "name": "John Doe",
      "role": "Software Engineer",
      "rating": "4",
      "trend": "improving"
    }
  ],
  "kpis": {
    "velocity": 45.5,
    "defect_density": 0.12,
    "recognition_rate": 0.85
  },
  "alerts": [
    {
      "employee_id": "E002",
      "title": "Low velocity",
      "summary": "Low velocity",
      "level": "warn"
    }
  ],
  "dataset_pdf": "/mnt/data/Hackathon.pdf"
}
```

**Data Processing:**
1. Loads employee data from data loader
2. Filters team by manager_id
3. Computes performance trends (H1 vs H2 ratings)
4. Calculates team-level KPIs
5. Generates alerts for low-performing employees (velocity < 5)

---

### 3. Employee Details (`/api/employee`)

#### `GET /api/employee/{employee_id}/dossier`
**Purpose:** Get comprehensive employee performance dossier

**Parameters:**
- `employee_id` (path): Employee identifier

**Response:**
```json
{
  "employee_id": "E001",
  "kpis": {
    "velocity": 12.5,
    "defect_density": 0.08,
    "recognition_count": 3
  },
  "feedback": [
    {
      "source": "Workday",
      "date": "2024-01-15",
      "comment": "Great collaboration on the project",
      "sentiment": "positive"
    },
    {
      "source": "ManagerEvaluation",
      "period": "H1-2024",
      "rating": "4",
      "comment": "Strong technical skills",
      "bias_type": null
    },
    {
      "source": "360",
      "date": "2024-02-10",
      "comment": "Excellent team player",
      "sentiment": "positive"
    }
  ],
  "evidence": [
    {
      "source": "JIRA",
      "sprint": "Sprint 23",
      "text": "Committed 25 SP; completed 23 SP"
    }
  ]
}
```

**Data Sources:**
1. **Workday Check-ins:** Manager 1:1 notes and feedback
2. **Manager Evaluations:** Formal H1/H2 performance ratings
3. **360 Feedback:** Peer and cross-functional feedback
4. **JIRA:** Sprint velocity and story point metrics
5. **GitHub:** Code quality metrics (defects, commits)
6. **Recognition:** Awards and acknowledgments

#### `GET /api/employee/{employee_id}/alerts`
**Purpose:** Get AI-generated alerts for specific employee

**Response:**
```json
[
  {
    "type": "bias_detected",
    "severity": "high",
    "message": "Potential recency bias in evaluation"
  }
]
```

---

### 4. AI Analysis (`/api/ai`)

#### `POST /api/ai/analyze`
**Purpose:** Run comprehensive AI analysis on employee performance

**Request Body:**
```json
{
  "employee_id": "E001"
}
```

**Response:**
```json
{
  "employee_id": "E001",
  "ai": {
    "sentiments": [
      {
        "sentiment": "positive",
        "confidence": 0.92
      }
    ],
    "themes": {
      "themes": ["collaboration", "technical excellence", "leadership"]
    },
    "bias": {
      "bias_detected": false,
      "bias_types": [],
      "confidence": 0.85
    },
    "alignment": {
      "alignment": "Strong",
      "reason": "Manager rating aligns with objective KPIs",
      "evidence_score": 0.88
    },
    "ai_summary": {
      "summary": "Employee demonstrates strong technical skills...",
      "strengths": ["Technical expertise", "Team collaboration"],
      "areas_of_focus": ["Time management"],
      "recommendation": ["Consider for senior role"],
      "confidence": 0.87
    }
  }
}
```

**AI Processing Pipeline:**
1. **Sentiment Analysis:** Analyzes all feedback comments using LLM
2. **Theme Extraction:** Identifies recurring themes in feedback
3. **Bias Detection:** Hybrid approach using rule-based and LLM analysis
4. **Alignment Check:** Validates manager ratings against objective KPIs
5. **Consolidated Summary:** Generates comprehensive AI insights
6. **Embeddings Indexing:** Creates semantic search index for feedback
7. **Explainability:** Adds evidence mapping for transparency

---

### 5. Calibration (`/api/calibration`)

#### `GET /api/calibration/{manager_id}/overview`
**Purpose:** Get manager calibration metrics and peer comparison

**Response:**
```json
{
  "manager_metrics": {
    "avg_rating": 3.8,
    "rating_distribution": {...}
  },
  "peer_comparison": {...},
  "recommended_actions": [...]
}
```

---

## Frontend Routes

Base URL: `http://localhost:4200`

### Route Configuration

| Route | Component | Purpose |
|-------|-----------|---------|
| `/` | DashboardPage | Team overview and KPIs |
| `/employee/:id` | DossierPage | Employee performance details |
| `/login` | LoginPage | User authentication |
| `/**` | Redirect to `/` | Fallback route |

---

### 1. Login Page (`/login`)

**Component:** `LoginPage`

**Purpose:** User authentication entry point

**Features:**
- Username/password input fields (Material form fields)
- Two-way data binding with `[(ngModel)]`
- Calls `POST /api/auth/login`
- Stores JWT token in AuthService
- Redirects to dashboard on success

**Default Credentials:**
- Username: `manager`
- Password: `password`

**UI Elements:**
- Material form fields for input
- Primary action button for login
- Centered card layout with gradient background

---

### 2. Dashboard Page (`/`)

**Component:** `DashboardPage`

**Purpose:** Manager's main view showing team overview

**API Calls:**
- `GET /api/manager/demo-manager/overview` (on page load and refresh)

**Data Displayed:**

**Team KPIs (Top Cards):**
- Team Velocity
- Defect Density
- Recognition Rate

**Team Members List:**
- Employee name and role
- Current rating (H1 or H2)
- Performance trend (improving/declining/stable)
- Click to navigate to employee dossier

**Alerts Panel:**
- Low velocity warnings
- Bias detection alerts
- Calibration recommendations

**Actions:**
- Refresh button: Reload team data
- Spec button: Link to dataset PDF
- Click employee card: Navigate to `/employee/:id`

---

### 3. Employee Dossier Page (`/employee/:id`)

**Component:** `DossierPage`

**Purpose:** Detailed employee performance analysis

**API Calls:**
- `GET /api/employee/:id/dossier` (on page load)
- `POST /api/ai/analyze` (when "Run AI Insights" clicked)

**Data Displayed:**

**Employee KPIs (Top Cards):**
- Velocity
- Defect Density
- Recognition Count

**Tabbed Interface:**

1. **Feedback Tab:**
   - All feedback from Workday, Manager Evaluations, 360
   - Source, date/period, comment, sentiment
   - Chronological display

2. **AI Insights Tab:**
   - AI-generated summary (loaded on demand)
   - Strengths and areas of focus
   - Recommendations
   - Bias detection results
   - Alignment analysis

3. **Evidence Tab:**
   - JIRA sprint data (expandable panels)
   - GitHub metrics
   - Objective performance evidence

**Quick Info Sidebar:**
- H1 and H2 ratings
- Export PDF button (future feature)
- Flag for Calibration button (future feature)

**Actions:**
- Back button: Return to dashboard
- Run AI Insights: Trigger AI analysis
- Export/Flag buttons: Future features

---

## Application Flow

### Complete User Journey

```mermaid
graph TD
    A[User Opens App] --> B[Login Page /login]
    B --> C{Valid Credentials?}
    C -->|No| B
    C -->|Yes| D[Store JWT Token]
    D --> E[Redirect to Dashboard /]
    E --> F[Load Team Overview API]
    F --> G[Display Team KPIs]
    G --> H[Display Team Members]
    G --> I[Display Alerts]
    H --> J{Click Employee?}
    J -->|Yes| K[Navigate to /employee/:id]
    K --> L[Load Employee Dossier API]
    L --> M[Display Employee KPIs]
    M --> N[Display Feedback Tab]
    N --> O{Click Run AI?}
    O -->|Yes| P[Call AI Analyze API]
    P --> Q[Display AI Insights]
    Q --> R[Show Bias Detection]
    Q --> S[Show Recommendations]
    O -->|No| T[View Evidence Tab]
    J -->|No| U[Click Refresh]
    U --> F
```

### Detailed Execution Flow

#### 1. **Application Start**
- Angular app bootstraps via `main.ts`
- `AppModule` loads all dependencies
- Router displays `LoginPage` (default for unauthenticated users)

#### 2. **Login Process**
1. User enters credentials in `LoginPage`
2. Form submits to `ApiService.login()`
3. Backend validates credentials in `POST /api/auth/login`
4. JWT token returned and stored in `AuthService`
5. `TokenInterceptor` adds token to all subsequent requests
6. Router navigates to `/` (DashboardPage)

#### 3. **Dashboard Load**
1. `DashboardPage.ngOnInit()` triggers
2. Calls `ApiService.getTeamOverview('demo-manager')`
3. Backend processes:
   - Loads employee data from CSV/database
   - Filters by manager_id
   - Computes team KPIs via `kpi_engine.py`
   - Generates alerts for low performers
4. Frontend displays:
   - Team KPI cards (velocity, defect density, recognition)
   - Team member list with ratings and trends
   - Alert panel with warnings

#### 4. **Employee Dossier Navigation**
1. User clicks employee card in dashboard
2. Router navigates to `/employee/:id`
3. `DossierPage.ngOnInit()` triggers
4. Calls `ApiService.getEmployeeDossier(employeeId)`
5. Backend aggregates:
   - Workday check-ins
   - Manager evaluations (H1/H2)
   - 360 feedback
   - JIRA sprint data
   - GitHub metrics
6. Frontend displays:
   - Employee KPI cards
   - Feedback tab (default view)
   - Evidence tab (expandable JIRA panels)

#### 5. **AI Analysis Trigger**
1. User clicks "Run AI Insights" button
2. Calls `ApiService.analyzeEmployeeAI(employeeId)`
3. Backend AI pipeline:
   - **Sentiment Analysis:** LLM analyzes all feedback comments
   - **Theme Extraction:** Identifies patterns (e.g., "collaboration", "technical skills")
   - **Bias Detection:** Checks for recency, halo, leniency bias
   - **Alignment Check:** Compares manager rating vs. objective KPIs
   - **Summary Generation:** Creates consolidated insights
   - **Embeddings:** Indexes feedback for semantic search
4. Frontend displays:
   - AI Insights tab with summary
   - Bias detection warnings
   - Alignment analysis
   - Recommendations

#### 6. **Data Refresh**
- User clicks "Refresh" on dashboard
- Re-fetches team overview
- Updates KPIs, team list, and alerts

---

## Data Flow Architecture

### Backend Data Pipeline

```mermaid
graph LR
    A[CSV Files] --> B[DataLoader Service]
    B --> C[KPI Engine]
    B --> D[Alerts Service]
    B --> E[API Endpoints]
    E --> F[Frontend]
    G[LLM Client] --> H[AI Service]
    H --> E
    I[Bias Service] --> H
    J[Embeddings Service] --> H
```

**Data Sources:**
- `employees.csv` - Employee master data
- `manager_eval.csv` - H1/H2 performance ratings
- `checkins.csv` - Workday 1:1 notes
- `feedback360.csv` - Peer feedback
- `jira.csv` - Sprint velocity data
- `github.csv` - Code quality metrics
- `recognition.csv` - Awards and kudos

### Frontend Data Flow

```mermaid
graph LR
    A[User Action] --> B[Component]
    B --> C[ApiService]
    C --> D[HTTP Interceptor]
    D --> E[Backend API]
    E --> F[Response]
    F --> D
    D --> C
    C --> B
    B --> G[Template Update]
```

**Key Services:**
- `ApiService` - HTTP client for all API calls
- `AuthService` - JWT token management
- `TokenInterceptor` - Adds auth header to requests

---

## Security & Authentication

### JWT Token Flow

1. **Login:** User submits credentials
2. **Token Generation:** Backend creates JWT with payload:
   ```json
   {
     "sub": "manager",
     "role": "manager",
     "exp": 1735123456
   }
   ```
3. **Storage:** Frontend stores token in `AuthService`
4. **Injection:** `TokenInterceptor` adds `Authorization: Bearer <token>` to all requests
5. **Validation:** Backend verifies token on protected endpoints
6. **Audit:** All actions logged in `audit_log` table

---

## Key Features

### 1. Performance KPIs
- **Velocity:** Average story points per sprint
- **Defect Density:** Bugs per 100 lines of code
- **Recognition Rate:** Awards/kudos frequency

### 2. AI-Powered Insights
- **Sentiment Analysis:** Positive/negative/neutral classification
- **Theme Extraction:** Recurring patterns in feedback
- **Bias Detection:** Identifies recency, halo, leniency bias
- **Alignment Check:** Validates ratings against objective data

### 3. Multi-Source Evidence
- Aggregates data from 6+ sources
- Provides transparent evidence trail
- Enables data-driven performance reviews

### 4. Real-Time Alerts
- Low velocity warnings
- Bias detection notifications
- Calibration recommendations

---

## Development & Deployment

### Backend Setup
```bash
cd genai_backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn src.main:app --reload
```

**Runs on:** `http://localhost:8000`

### Frontend Setup
```bash
cd genai_frontend
npm install
npm start
```

**Runs on:** `http://localhost:4200`

---

## Future Enhancements

1. **Export to PDF:** Generate performance review PDFs
2. **Calibration Workflow:** Manager peer comparison and rating normalization
3. **Real-time Notifications:** WebSocket alerts for new feedback
4. **Advanced Analytics:** Predictive performance modeling
5. **Mobile App:** iOS/Android native applications
