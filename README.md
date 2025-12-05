# Voyage - Backend API

The backend service for **Voyage**, an AI-powered travel itinerary generator. This service handles the core logic of generating itineraries using LLMs, fetching relevant imagery, and creating downloadable PDF documents.

## 🧠 Core Logic & Approach
- **AI Orchestration:** Utilizes the Groq API (Llama 3.3) to generate structured, JSON-formatted itineraries that are contextually rich and personalized.
- **Dynamic PDF Generation:** Uses `ReportLab` to programmatically build professional PDF documents from the generated itinerary data, complete with styling and layout.
- **Image Service:** Acts as a proxy to fetch and cache relevant images for destinations and activities, ensuring the frontend looks vibrant and engaging.

## 🛠️ Tech Stack
- **Framework:** FastAPI
- **Language:** Python 3.10+
- **AI Model:** Llama 3.3 (via Groq API)
- **PDF Engine:** ReportLab
- **HTTP Client:** Requests / Httpx

## 🚀 Getting Started

1. **Create a virtual environment:**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Mac/Linux
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment Setup:**
   Create a `.env` file in the root directory and add your API keys:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

4. **Run the server:**
   ```bash
   uvicorn main:app --reload
   ```

5. **Access the API:**
   - Base URL: [http://localhost:8000](http://localhost:8000)
   - Interactive Docs (Swagger UI): [http://localhost:8000/docs](http://localhost:8000/docs)
