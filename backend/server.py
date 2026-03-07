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
    content_type: Optional[str] = None  # For YouTube: "Shorts" or "Long Video"
    niche: Optional[str] = None

class ScriptRequest(BaseModel):
    idea: str
    platform: str
    language: str
    content_type: Optional[str] = None
    niche: Optional[str] = None

class CaptionRequest(BaseModel):
    topic: str
    platform: str
    language: str
    content_type: Optional[str] = None
    niche: Optional[str] = None

class ThumbnailRequest(BaseModel):
    video_title: str
    platform: str
    language: str
    content_type: Optional[str] = None
    niche: Optional[str] = None

class HooksRequest(BaseModel):
    platform: str
    language: str
    content_type: Optional[str] = None
    niche: Optional[str] = None

class TrendingRequest(BaseModel):
    platform: str
    language: str
    content_type: Optional[str] = None
    niche: Optional[str] = None

class PlannerRequest(BaseModel):
    platform: str
    niche: str
    language: str
    content_type: Optional[str] = None

class MediaAnalysisRequest(BaseModel):
    image_data: str  # base64 encoded image
    platform: str
    language: str
    content_type: Optional[str] = None
    analysis_type: str  # "ideas", "script", "caption"

class HashtagRequest(BaseModel):
    topic: str
    platform: str
    language: str
    niche: Optional[str] = None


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


# Helper function for language-specific instructions
def get_language_instruction(language: str) -> str:
    """Return language-specific instructions for proper script rendering"""
    instructions = {
        "English": "Language: English",
        "Hindi": "Language: Hindi - Write in Devanagari script (देवनागरी). Example: 'एक रील बनाओ जिसमें लोग पहले कोई joke बताओ कहते दिखें।'",
        "Hinglish": "Language: Hinglish - Write Hindi words using English/Roman letters. Example: 'Ek reel banao jisme log pehle koi joke batao bolte dikhe.'",
        "Marathi": "Language: Marathi - Write in Devanagari script (देवनागरी). Use Marathi vocabulary and grammar.",
        "Telugu": "Language: Telugu - Write in Telugu script (తెలుగు లిపి). Use Telugu vocabulary and grammar.",
    }
    return instructions.get(language, f"Language: {language}")


# API Routes
@api_router.get("/")
async def root():
    return {"message": "Turbo Creator AI API"}


@api_router.post("/generate-ideas")
async def generate_ideas(request: ContentRequest):
    """Generate 10 content ideas based on topic, platform, and language"""
    
    # Determine content type context for YouTube
    content_context = ""
    if request.platform == "YouTube" and request.content_type:
        if request.content_type == "Shorts":
            content_context = " (YouTube Shorts - short-form, under 60 seconds)"
        elif request.content_type == "Long Video":
            content_context = " (Long-form YouTube video - detailed and comprehensive)"
    
    # Niche context
    niche_context = f" in the {request.niche} niche" if request.niche else ""
    
    # Language script instruction
    language_instruction = get_language_instruction(request.language)
    
    # Platform-specific prompt formatting
    platform_prompts = {
        "Instagram": f"""Generate 10 creative Instagram Reels ideas about "{request.topic}"{niche_context}.
        
{language_instruction}

For each idea, provide:
• Hook: A 3-5 second attention-grabber
• Scene Concept: Brief reel scene description
• Description: What makes this engaging{f" for {request.niche} audience" if request.niche else ""}

Format each idea as:
[Number]. 
🎣 Hook: [hook text]
🎬 Scene: [scene description]
📝 Description: [why it works]

Focus ONLY on Reels. No carousels or static posts.{f" Make content relevant to {request.niche} niche." if request.niche else ""}""",

        "YouTube": f"""Generate 10 creative YouTube{content_context} ideas about "{request.topic}"{niche_context}.
        
{language_instruction}

{"Format for Shorts:" if request.content_type == "Shorts" else "Format for Long Videos:"}
{"[Number]. Hook + Quick Concept (under 60 seconds)" if request.content_type == "Shorts" else "[Number]. Title | Hook | Structure (intro/main points/conclusion)"}

Make them engaging and optimized for YouTube{content_context}.{f" Focus on {request.niche} content." if request.niche else ""}""",

        "TikTok": f"""Generate 10 viral TikTok ideas about "{request.topic}"{niche_context}.
        
{language_instruction}

For each idea, provide:
• Hook: Opening line that stops the scroll
• Concept: Quick video idea
• Trend: How to make it viral{f" in the {request.niche} space" if request.niche else ""}

Format: [Number]. Hook → Concept → Trend tip""",

        "Facebook": f"""Generate 10 Facebook content ideas about "{request.topic}"{niche_context}.
        
{language_instruction}

Mix of:
• Short video ideas
• Engaging post concepts
• Question posts for engagement

Format: [Number]. [Content type] - [Idea] - [Why it works{f" for {request.niche}" if request.niche else ""}]""",

        "Twitter": f"""Generate 10 Twitter/X content ideas about "{request.topic}"{niche_context}.
        
{language_instruction}

Include:
• Funny tweet concepts
• Thread ideas (with structure)
• Engagement questions
• Hot take tweets

Format: [Number]. [Type] - [Content idea] - [Engagement hook{f" for {request.niche} audience" if request.niche else ""}]"""
    }
    
    # Use platform-specific prompt or default
    prompt = platform_prompts.get(request.platform, f"""Generate 10 creative content ideas for {request.platform}{content_context} about "{request.topic}"{niche_context}.
    
    {language_instruction}
    
    Return ONLY a numbered list (1-10) of content ideas. Each idea should be one line, specific and actionable for {request.platform}{content_context}.
    {f"Focus on {request.niche} niche content." if request.niche else ""} {language_instruction}""")
    
    response = await generate_content(prompt)
    return {"ideas": response, "platform": request.platform, "language": request.language, "content_type": request.content_type}


@api_router.post("/generate-script")
async def generate_script(request: ScriptRequest):
    """Generate a structured script with Hook and 3 scenes"""
    
    # Determine content type context for YouTube
    content_context = ""
    if request.platform == "YouTube" and request.content_type:
        if request.content_type == "Shorts":
            content_context = " (YouTube Shorts - 30-60 seconds, quick and engaging)"
        elif request.content_type == "Long Video":
            content_context = " (Long-form YouTube video - 5-15 minutes, detailed and comprehensive)"
    
    # Niche context
    niche_context = f" in the {request.niche} niche" if request.niche else ""
    
    # Language script instruction
    language_instruction = get_language_instruction(request.language)
    
    prompt = f"""Create a video script for {request.platform}{content_context} about: "{request.idea}"{niche_context}
    
    {language_instruction}
    
    Format the script exactly as follows:
    
    🎣 HOOK:
    [Write an attention-grabbing opening hook - 5-10 seconds{f" relevant to {request.niche}" if request.niche else ""}]
    
    🎬 SCENE 1:
    [First main point or scene]
    
    🎬 SCENE 2:
    [Second main point or scene]
    
    🎬 SCENE 3:
    [Third main point or conclusion]
    
    Make it engaging and platform-appropriate for {request.platform}{content_context}.{f" Focus on {request.niche} content." if request.niche else ""} {language_instruction}"""
    
    response = await generate_content(prompt)
    return {"script": response, "platform": request.platform, "language": request.language, "content_type": request.content_type}


@api_router.post("/generate-caption")
async def generate_caption(request: CaptionRequest):
    """Generate caption with relevant hashtags"""
    
    # Determine content type context for YouTube
    content_context = ""
    if request.platform == "YouTube" and request.content_type:
        if request.content_type == "Shorts":
            content_context = " (YouTube Shorts)"
        elif request.content_type == "Long Video":
            content_context = " (Long-form YouTube video)"
    
    # Niche context
    niche_context = f" in the {request.niche} niche" if request.niche else ""
    
    # Language script instruction
    language_instruction = get_language_instruction(request.language)
    
    prompt = f"""Create an engaging {request.platform}{content_context} caption about "{request.topic}"{niche_context}.
    
    {language_instruction}
    
    Include:
    1. A captivating caption (2-3 sentences{f" relevant to {request.niche}" if request.niche else ""})
    2. 10-15 relevant hashtags{f" for {request.niche} niche" if request.niche else ""}
    
    Format:
    CAPTION:
    [Your engaging caption here]
    
    HASHTAGS:
    #hashtag1 #hashtag2 #hashtag3 ...
    
    Make it suitable for {request.platform}{content_context}.{f" Focus on {request.niche} audience." if request.niche else ""} {language_instruction}"""
    
    response = await generate_content(prompt)
    return {"caption": response, "platform": request.platform, "language": request.language, "content_type": request.content_type}


@api_router.post("/generate-thumbnail")
async def generate_thumbnail(request: ThumbnailRequest):
    """Generate thumbnail text and concept"""
    
    # Determine content type context for YouTube
    content_context = ""
    if request.platform == "YouTube" and request.content_type:
        if request.content_type == "Shorts":
            content_context = " (YouTube Shorts - mobile-first, vertical format)"
        elif request.content_type == "Long Video":
            content_context = " (Long-form YouTube video - horizontal format)"
    
    # Niche context
    niche_context = f" in the {request.niche} niche" if request.niche else ""
    
    # Language script instruction
    language_instruction = get_language_instruction(request.language)
    
    prompt = f"""Create a thumbnail concept for this {request.platform}{content_context} video: "{request.video_title}"{niche_context}
    
    {language_instruction}
    
    Provide:
    1. THUMBNAIL TEXT: 3-5 bold words that grab attention{f" for {request.niche} audience" if request.niche else ""}
    2. THUMBNAIL CONCEPT: Visual description (background, colors, facial expression, text placement)
    
    Format exactly as:
    
    📝 THUMBNAIL TEXT:
    [3-5 attention-grabbing words]
    
    🎨 THUMBNAIL CONCEPT:
    [Detailed visual description including colors, composition, and elements]
    
    Make it click-worthy for {request.platform}{content_context}.{f" Focus on {request.niche} visual style." if request.niche else ""} {language_instruction}"""
    
    response = await generate_content(prompt)
    return {"thumbnail": response, "platform": request.platform, "language": request.language, "content_type": request.content_type}


@api_router.post("/generate-hooks")
async def generate_hooks(request: HooksRequest):
    """Generate viral hooks for social media videos"""
    
    # Determine content type context for YouTube
    content_context = ""
    if request.platform == "YouTube" and request.content_type:
        if request.content_type == "Shorts":
            content_context = " (YouTube Shorts - very short, punchy hooks)"
        elif request.content_type == "Long Video":
            content_context = " (Long-form YouTube video - intriguing hooks)"
    
    # Niche context
    niche_context = f" in the {request.niche} niche" if request.niche else ""
    
    # Language script instruction
    language_instruction = get_language_instruction(request.language)
    
    prompt = f"""Generate 10 viral video hooks for {request.platform}{content_context}{niche_context}.
    
    {language_instruction}
    
    These should be attention-grabbing opening lines that make people stop scrolling.{f" Focus on {request.niche} content - make them funny, entertaining, and comedy-focused." if request.niche and 'comedy' in request.niche.lower() else ""}
    
    Return ONLY a numbered list (1-10) of hooks. Each hook should be one powerful sentence.
    Make them suitable for {request.platform}{content_context}{niche_context}. {language_instruction}"""
    
    response = await generate_content(prompt)
    return {"hooks": response, "platform": request.platform, "language": request.language, "content_type": request.content_type}


@api_router.post("/trending-topics")
async def trending_topics(request: TrendingRequest):
    """Get AI-suggested trending topics based on platform"""
    
    # Determine content type context for YouTube
    content_context = ""
    if request.platform == "YouTube" and request.content_type:
        if request.content_type == "Shorts":
            content_context = " (YouTube Shorts - trending short-form content)"
        elif request.content_type == "Long Video":
            content_context = " (Long-form YouTube videos - trending detailed content)"
    
    # Niche context
    niche_context = f" in the {request.niche} niche" if request.niche else ""
    
    # Language script instruction
    language_instruction = get_language_instruction(request.language)
    
    prompt = f"""List 10 trending content topics for {request.platform}{content_context}{niche_context} in 2025.
    
    {language_instruction}
    
    Include topics that are:
    - Currently popular and engaging
    - Suitable for content creators{f" in the {request.niche} space" if request.niche else ""}
    - Platform-specific for {request.platform}{content_context}
    
    Return ONLY a numbered list (1-10) of trending topics. Each topic should be specific and actionable.
    {language_instruction}"""
    
    response = await generate_content(prompt)
    return {"trending": response, "platform": request.platform, "language": request.language, "content_type": request.content_type}


@api_router.post("/content-planner")
async def content_planner(request: PlannerRequest):
    """Generate a weekly content plan"""
    
    # Determine content type context for YouTube
    content_context = ""
    if request.platform == "YouTube" and request.content_type:
        if request.content_type == "Shorts":
            content_context = " (YouTube Shorts - short daily content)"
        elif request.content_type == "Long Video":
            content_context = " (Long-form YouTube videos - weekly main content)"
    
    # Language script instruction
    language_instruction = get_language_instruction(request.language)
    
    prompt = f"""Create a weekly content plan for a {request.niche} creator on {request.platform}{content_context}.
    
    {language_instruction}
    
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
    
    Make it strategic and balanced for {request.platform}{content_context}. {language_instruction}"""
    
    response = await generate_content(prompt)
    return {"plan": response, "platform": request.platform, "niche": request.niche, "language": request.language, "content_type": request.content_type}


@api_router.post("/analyze-media")
async def analyze_media(request: MediaAnalysisRequest):
    """Analyze uploaded image/video and generate content based on it"""
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage, ImageContent
        
        # Language script instruction
        language_instruction = get_language_instruction(request.language)
        
        # Content type context
        content_context = ""
        if request.platform == "YouTube" and request.content_type:
            if request.content_type == "Shorts":
                content_context = " (YouTube Shorts)"
            elif request.content_type == "Long Video":
                content_context = " (Long-form YouTube video)"
        
        # Different prompts based on analysis type
        analysis_prompts = {
            "ideas": f"""Analyze this image/video and generate 10 creative content ideas for {request.platform}{content_context}.
            
{language_instruction}

Based on what you see in the image:
- Understand the context, subject, mood, and setting
- Generate relevant content ideas that match this visual style
- Make ideas specific to {request.platform}

{"For Instagram Reels, include: Hook, Scene Concept, Description" if request.platform == "Instagram" else ""}
{"For YouTube Shorts, include: Hook + Quick Concept" if request.platform == "YouTube" and request.content_type == "Shorts" else ""}
{"For YouTube Long Videos, include: Title + Hook + Structure" if request.platform == "YouTube" and request.content_type == "Long Video" else ""}

{language_instruction}""",
            
            "script": f"""Analyze this image/video and create a video script for {request.platform}{content_context}.
            
{language_instruction}

Based on the visual content, create a script with:
🎣 HOOK: [Attention-grabbing opening]
🎬 SCENE 1: [First main point]
🎬 SCENE 2: [Second main point]
🎬 SCENE 3: [Conclusion]

Make it match the style and mood of the image/video.
{language_instruction}""",
            
            "caption": f"""Analyze this image/video and create an engaging caption with hashtags for {request.platform}{content_context}.
            
{language_instruction}

Based on what you see:
CAPTION:
[2-3 sentence engaging caption that describes or relates to the image/video]

HASHTAGS:
[10-15 relevant hashtags]

{language_instruction}"""
        }
        
        prompt = analysis_prompts.get(request.analysis_type, analysis_prompts["ideas"])
        
        # Use Vision model for image analysis
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=str(uuid.uuid4()),
            system_message="You are a creative social media content assistant with vision capabilities. Analyze images/videos and generate platform-specific content."
        ).with_model("openai", "gpt-5.1")
        
        # Create message with image - use 'data' parameter instead of 'url'
        user_message = UserMessage(
            text=prompt,
            images=[ImageContent(data=request.image_data)]  # Changed from url to data
        )
        
        response = await chat.send_message(user_message)
        
        return {
            "content": response,
            "platform": request.platform,
            "language": request.language,
            "content_type": request.content_type,
            "analysis_type": request.analysis_type
        }
        
    except Exception as e:
        logger.error(f"Media analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Media analysis failed: {str(e)}")


@api_router.post("/trending-hashtags")
async def trending_hashtags(request: HashtagRequest):
    """Generate trending hashtags based on topic, platform, and niche"""
    
    # Language script instruction
    language_instruction = get_language_instruction(request.language)
    
    # Niche context
    niche_context = f" in the {request.niche} niche" if request.niche else ""
    
    prompt = f"""Generate 20 trending and relevant hashtags for {request.platform}{niche_context} about "{request.topic}".
    
    {language_instruction}
    
    Include a mix of:
    - Popular trending hashtags (high reach)
    - Niche-specific hashtags (targeted audience)
    - Branded/unique hashtags
    - Mix of high, medium, and low competition tags
    
    Return ONLY the hashtags in a clean list format:
    #hashtag1 #hashtag2 #hashtag3 ...
    
    Make them highly relevant to {request.platform} and optimized for discoverability.
    {language_instruction}"""
    
    response = await generate_content(prompt)
    return {"hashtags": response, "platform": request.platform, "topic": request.topic, "language": request.language}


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
