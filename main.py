import os
import json
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from io import BytesIO
from datetime import datetime

load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
from groq import Groq
from models import ItineraryRequest, ItineraryResponse

# PDF generation imports
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT

from pdf_generator import generate_itinerary_pdf

app = FastAPI(title="Voyage AI")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Groq client
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT = """
You are an expert travel planner. Generate a detailed day-by-day itinerary based on the user's destination, duration, and interests.
You MUST return the response in valid JSON format matching this structure:
{
    "trip_title": "Trip Title",
    "days": [
        {
            "day": 1,
            "title": "Day Title",
            "activities": [
                {
                    "name": "Activity Name",
                    "description": "Short description",
                    "time": "09:00 AM",
                    "lat": 0.0,
                    "lon": 0.0
                }
            ]
        }
    ]
}
IMPORTANT: Provide realistic coordinates (latitude and longitude) for each activity.
"""

from services import ImageService

# Initialize Image Service
image_service = ImageService()

@app.get("/hero_images")
async def get_hero_images():
    """Get a list of hero images for the landing page"""
    destinations = ["Santorini", "Kyoto", "Paris", "New York", "Maldives"]
    images = []
    
    for dest in destinations:
        img_url = image_service.get_image(dest)
        images.append({
            "name": dest,
            "img": img_url
        })
    
    return images

@app.post("/generate_itinerary", response_model=ItineraryResponse)
async def generate_itinerary(request: ItineraryRequest):
    print(f"DEBUG: generate_itinerary called with destination={request.destination}")
    try:
        prompt = f"Destination: {request.destination}\nDuration: {request.days} days\nInterests: {request.interests}\nGenerate a structured itinerary."
        
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            response_format={"type": "json_object"}
        )
        
        response_content = chat_completion.choices[0].message.content
        itinerary_data = json.loads(response_content)
        
        print(f"DEBUG: Itinerary Data: {json.dumps(itinerary_data, indent=2)}")
        
        # Add image URLs for each activity
        days = itinerary_data.get("days", [])
        print(f"DEBUG: Found {len(days)} days")
        for day in days:
            activities = day.get("activities", [])
            print(f"DEBUG: Found {len(activities)} activities in day {day.get('day')}")
            for activity in activities:
                # Create search query from activity name and destination
                search_query = f"{activity.get('name', '')} {request.destination}"
                print(f"DEBUG: Calling image_service for {search_query}")
                activity["image_url"] = image_service.get_image(search_query)
        
        return itinerary_data
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    return {"message": "Voyage AI API is running"}



@app.post("/generate_itinerary_pdf")
async def generate_itinerary_pdf_endpoint(itinerary_data: ItineraryResponse):
    """Generate and download PDF of the itinerary"""
    try:
        pdf_buffer = generate_itinerary_pdf(itinerary_data.dict())
        
        return StreamingResponse(
            pdf_buffer,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=wanderlust_itinerary_{datetime.now().strftime('%Y%m%d')}.pdf"
            }
        )
    except Exception as e:
        print(f"PDF Generation Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
