from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime
from emergentintegrations.llm.chat import LlmChat, UserMessage


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# OpenAI API Key
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY')

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class ContentRequest(BaseModel):
    topic: str
    platform: str
    language: str

class ScriptRequest(BaseModel):
    idea: str
    platform: str
    language: str

class CaptionRequest(BaseModel):
    topic: str
    platform: str
    language: str

class ThumbnailRequest(BaseModel):
    video_title: str
    platform: str
    language: str

class HooksRequest(BaseModel):
    platform: str
    language: str

class TrendingRequest(BaseModel):
    platform: str
    language: str

class PlannerRequest(BaseModel):
    platform: str
    niche: str
    language: str


# Helper function to call OpenAI
async def generate_content(prompt: str) -> str:
    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=str(uuid.uuid4()),
            system_message="You are a creative social media content assistant. Generate engaging, platform-specific content."
        ).with_model("openai", "gpt-5.1")
        
        user_message = UserMessage(text=prompt)
        response = await chat.send_message(user_message)
        return response
    except Exception as e:
        logger.error(f"OpenAI API Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"AI generation failed: {str(e)}")


# API Routes
@api_router.get("/")
async def root():
    return {"message": "Turbo Creator AI API"}


@api_router.post("/generate-ideas")
async def generate_ideas(request: ContentRequest):
    """Generate 10 content ideas based on topic, platform, and language"""
    prompt = f"""Generate 10 creative content ideas for {request.platform} about "{request.topic}".
    
    Language: {request.language}
    
    Return ONLY a numbered list (1-10) of content ideas. Each idea should be one line, specific and actionable for {request.platform}.
    Make sure the ideas are in {request.language} language."""
    
    response = await generate_content(prompt)
    return {"ideas": response, "platform": request.platform, "language": request.language}


@api_router.post("/generate-script")
async def generate_script(request: ScriptRequest):
    """Generate a structured script with Hook and 3 scenes"""
    prompt = f"""Create a video script for {request.platform} about: "{request.idea}"
    
    Language: {request.language}
    
    Format the script exactly as follows:
    
    🎣 HOOK:
    [Write an attention-grabbing opening hook - 5-10 seconds]
    
    🎬 SCENE 1:
    [First main point or scene]
    
    🎬 SCENE 2:
    [Second main point or scene]
    
    🎬 SCENE 3:
    [Third main point or conclusion]
    
    Make it engaging and platform-appropriate for {request.platform}. Write in {request.language}."""
    
    response = await generate_content(prompt)
    return {"script": response, "platform": request.platform, "language": request.language}


@api_router.post("/generate-caption")
async def generate_caption(request: CaptionRequest):
    """Generate caption with relevant hashtags"""
    prompt = f"""Create an engaging {request.platform} caption about "{request.topic}".
    
    Language: {request.language}
    
    Include:
    1. A captivating caption (2-3 sentences)
    2. 10-15 relevant hashtags
    
    Format:
    CAPTION:
    [Your engaging caption here]
    
    HASHTAGS:
    #hashtag1 #hashtag2 #hashtag3 ...
    
    Make it suitable for {request.platform} and write in {request.language}."""
    
    response = await generate_content(prompt)
    return {"caption": response, "platform": request.platform, "language": request.language}


@api_router.post("/generate-thumbnail")
async def generate_thumbnail(request: ThumbnailRequest):
    """Generate thumbnail text and concept"""
    prompt = f"""Create a thumbnail concept for this {request.platform} video: "{request.video_title}"
    
    Language: {request.language}
    
    Provide:
    1. THUMBNAIL TEXT: 3-5 bold words that grab attention
    2. THUMBNAIL CONCEPT: Visual description (background, colors, facial expression, text placement)
    
    Format exactly as:
    
    📝 THUMBNAIL TEXT:
    [3-5 attention-grabbing words]
    
    🎨 THUMBNAIL CONCEPT:
    [Detailed visual description including colors, composition, and elements]
    
    Make it click-worthy for {request.platform}. Use {request.language}."""
    
    response = await generate_content(prompt)
    return {"thumbnail": response, "platform": request.platform, "language": request.language}


@api_router.post("/generate-hooks")
async def generate_hooks(request: HooksRequest):
    """Generate viral hooks for social media videos"""
    prompt = f"""Generate 10 viral video hooks for {request.platform}.
    
    Language: {request.language}
    
    These should be attention-grabbing opening lines that make people stop scrolling.
    
    Return ONLY a numbered list (1-10) of hooks. Each hook should be one powerful sentence.
    Make them suitable for {request.platform} and write in {request.language}."""
    
    response = await generate_content(prompt)
    return {"hooks": response, "platform": request.platform, "language": request.language}


@api_router.post("/trending-topics")
async def trending_topics(request: TrendingRequest):
    """Get AI-suggested trending topics based on platform"""
    prompt = f"""List 10 trending content topics for {request.platform} in 2025.
    
    Language: {request.language}
    
    Include topics that are:
    - Currently popular and engaging
    - Suitable for content creators
    - Platform-specific for {request.platform}
    
    Return ONLY a numbered list (1-10) of trending topics. Each topic should be specific and actionable.
    Write in {request.language}."""
    
    response = await generate_content(prompt)
    return {"trending": response, "platform": request.platform, "language": request.language}


@api_router.post("/content-planner")
async def content_planner(request: PlannerRequest):
    """Generate a weekly content plan"""
    prompt = f"""Create a weekly content plan for a {request.niche} creator on {request.platform}.
    
    Language: {request.language}
    
    Format exactly as:
    
    📅 MONDAY:
    [Content type and brief description]
    
    📅 TUESDAY:
    [Content type and brief description]
    
    📅 WEDNESDAY:
    [Content type and brief description]
    
    📅 THURSDAY:
    [Content type and brief description]
    
    📅 FRIDAY:
    [Content type and brief description]
    
    📅 SATURDAY:
    [Content type and brief description]
    
    📅 SUNDAY:
    [Content type and brief description]
    
    Make it strategic and balanced for {request.platform}. Write in {request.language}."""
    
    response = await generate_content(prompt)
    return {"plan": response, "platform": request.platform, "niche": request.niche, "language": request.language}


# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
