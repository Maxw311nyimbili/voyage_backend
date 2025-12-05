import os
import requests
import random
from cachetools import TTLCache
from typing import Optional

class ImageService:
    def __init__(self):
        self.brave_api_key = os.environ.get("BRAVE_API_KEY")
        # Cache up to 100 queries for 1 hour
        self.cache = TTLCache(maxsize=100, ttl=3600)
        
        self.fallbacks = [
            'https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=800&q=80',  # Paris
            'https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=800&q=80',  # City
            'https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?w=800&q=80',  # Travel
            'https://images.unsplash.com/photo-1488646953014-85cb44e25828?w=800&q=80',  # Architecture
            'https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?w=800&q=80',  # Landscape
        ]

    def get_image(self, query: str) -> str:
        """
        Fetch a high-quality image URL for the given query using Brave Search.
        Returns a fallback URL if fetching fails.
        """
        import time
        time.sleep(1.1) # Rate limit: 1 request per second for Brave Free Tier
        
        # Check cache first
        if query in self.cache:
            print(f"DEBUG: Cache hit for '{query}'")
            return self.cache[query]

        if not self.brave_api_key:
            print("DEBUG: No Brave API key found, using fallback")
            return random.choice(self.fallbacks)

        try:
            # Enhance query for better results
            enhanced_query = f"{query} tourism landmark high quality view"
            print(f"DEBUG: Fetching image for '{enhanced_query}'")

            url = "https://api.search.brave.com/res/v1/images/search"
            headers = {
                "Accept": "application/json",
                "Accept-Encoding": "gzip",
                "X-Subscription-Token": self.brave_api_key
            }
            params = {
                "q": enhanced_query,
                "count": 15,  # Fetch more to filter
                "search_lang": "en",
                "safesearch": "strict",
                "size": "Large", # Prefer large images
                "aspect_ratio": "Wide" # Prefer landscape orientation
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                results = data.get("results", [])
                
                # Filter for high-quality images
                valid_images = []
                for result in results:
                    props = result.get("properties", {})
                    img_url = props.get("url")
                    width = props.get("width", 0)
                    height = props.get("height", 0)
                    
                    # Strict filtering: min 800x600, reasonable aspect ratio
                    if img_url and width >= 800 and height >= 600:
                        aspect_ratio = width / height if height > 0 else 0
                        if 1.2 <= aspect_ratio <= 2.0:  # Landscape preferred
                            valid_images.append(img_url)
                
                if valid_images:
                    # Pick a random one from top 3 to avoid always showing the same one if multiple good ones exist
                    # But for consistency, maybe just take the first one? Let's take the first one for relevance.
                    selected_image = valid_images[0]
                    self.cache[query] = selected_image
                    print(f"DEBUG: Found high-quality image: {selected_image}")
                    return selected_image
                
                # Fallback to any result if strict filtering failed
                if results:
                    fallback_url = results[0].get("properties", {}).get("url")
                    if fallback_url:
                        self.cache[query] = fallback_url
                        print(f"DEBUG: Using fallback Brave result: {fallback_url}")
                        return fallback_url
            else:
                print(f"DEBUG: Brave API failed: {response.status_code} - {response.text}")
            
        except Exception as e:
            print(f"DEBUG: Brave API error: {e}")

        # Final fallback
        return random.choice(self.fallbacks)
