# GNP-Insights-Evidence-Analysis-Validation
An AI-powered evidence analysis platform for the GNP Foundation case study. Processes stakeholder interview notes and organisational data to identify key themes, validate findings across sources, compare qualitative insights with quantitative metrics, and support evidence-based recommendations.
## Installation & Setup

### Prerequisites
- Python 3.13
- Git
- OpenAI API key

### 1. Clone the repository

```bash
git clone <repository-url>
cd <repository-folder>
```

### 2. Create a virtual environment

```powershell
py -3.13 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_api_key_here
```

### 5. Run the application

```bash
streamlit run app.py
```

Open your browser and navigate to:

`http://localhost:8501`

### Subsequent launches

Activate the existing virtual environment and run:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```
