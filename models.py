from pydantic import BaseModel
from typing import List, Optional

class ItineraryRequest(BaseModel):
    destination: str
    days: int
    interests: str

class Activity(BaseModel):
    name: str
    description: str
    time: str
    lat: float
    lon: float
    location_id: Optional[str] = None
    image_url: Optional[str] = None

class DayPlan(BaseModel):
    day: int
    title: str
    activities: List[Activity]

class ItineraryResponse(BaseModel):
    trip_title: str
    days: List[DayPlan]
