from fastapi import APIRouter, HTTPException
from app.models.schemas import ResearchRequest, ResearchResponse, ResearchResult
from app.services.tavily_service import tavily_service
from app.services.grok_service import grok_service
from datetime import datetime

router = APIRouter(prefix="/api", tags=["Medical Research"])

@router.post("/research", response_model=ResearchResponse)
async def search_medical_research(request: ResearchRequest):
    """Search medical research from trusted sources"""
    try:
        # Search medical research
        raw_results = tavily_service.search_medical_research(
            query=request.query,
            max_results=request.max_results,
            focus_area=request.focus_area
        )
        
        # Format results
        formatted_results = tavily_service.format_results(raw_results, request.language)
        
        # Calculate research quality score
        quality_score = tavily_service.calculate_research_quality_score(formatted_results)
        
        # Generate AI summary of top results
        top_results_text = "\n\n".join([
            f"Source: {r['title']}\nContent: {r['content']}"
            for r in formatted_results[:3]
        ])
        
        if request.language == "ro":
            summary_prompt = f"""
Pe baza acestor rezultate de cercetare medicală, furnizează un rezumat clar în 2-3 fraze:

{top_results_text}

Concentrează-te pe informațiile cheie și cele mai importante descoperiri.
"""
        else:
            summary_prompt = f"""
Based on these medical research results, provide a clear summary in 2-3 sentences:

{top_results_text}

Focus on key information and most important findings.
"""
        
        summary = grok_service.generate_medical_response(
            message=summary_prompt,
            language=request.language
        )
        
        # Convert to ResearchResult objects
        research_results = [
            ResearchResult(
                title=r["title"],
                url=r["url"],
                content=r["content"],
                score=r["score"],
                source_type=r["source_type"],
                published_date=r.get("published_date")
            )
            for r in formatted_results
        ]
        
        return ResearchResponse(
            query=request.query,
            results=research_results,
            summary=summary,
            total_sources=len(research_results),
            research_quality_score=quality_score,
            timestamp=datetime.now()
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Medical research error: {str(e)}"
        )

@router.get("/research/trending")
async def get_trending_medical_topics(language: str = "en"):
    """Get trending medical research topics"""
    try:
        trending_topics = [
            "COVID-19 latest research",
            "diabetes management 2024",
            "heart disease prevention",
            "mental health innovations",
            "cancer treatment advances"
        ]
        
        if language == "ro":
            trending_topics = [
                "cercetări recente COVID-19",
                "managementul diabetului 2024",
                "prevenirea bolilor de inimă",
                "inovații în sănătatea mentală",
                "progrese în tratamentul cancerului"
            ]
        
        return {
            "trending_topics": trending_topics,
            "language": language,
            "last_updated": datetime.now(),
            "note": "Click on any topic to search for latest research"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Trending topics error: {str(e)}"
        )

@router.get("/research/romanian-health")
async def romanian_health_resources():
    """Get Romanian-specific health resources and information"""
    return {
        "health_ministry": {
            "name": "Ministerul Sănătății României",
            "website": "https://ms.ro",
            "description": "Official health ministry website"
        },
        "emergency_numbers": {
            "general_emergency": "112",
            "ambulance": "112",
            "poison_control": "021 318 36 06"
        },
        "major_hospitals": [
            {
                "name": "Spitalul Universitar de Urgență București",
                "website": "https://suub.ro",
                "specialties": ["Emergency", "Cardiology", "Neurology"]
            },
            {
                "name": "Institutul de Boli Cardiovasculare C.C. Iliescu",
                "website": "https://cardiologie.ro",
                "specialties": ["Cardiology", "Cardiac Surgery"]
            }
        ],
        "health_insurance": {
            "name": "Casa Națională de Asigurări de Sănătate",
            "website": "https://cnas.ro",
            "description": "National health insurance information"
        },
        "timestamp": datetime.now()
    }
