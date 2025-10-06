from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from app.models.schemas import (
    ChatRequest, ChatResponse,
    AnalysisRequest, AnalysisResponse,
    ImageAnalysisResponse
)
from app.services.grok_service import grok_service
from datetime import datetime
import uuid

router = APIRouter(prefix="/api", tags=["Medical Consultation"])

@router.post("/chat", response_model=ChatResponse)
async def medical_consultation(request: ChatRequest):
    """Medical consultation chat with Grok AI"""
    try:
        response_text = grok_service.generate_medical_response(
            message=request.message,
            language=request.language,
            context=request.context or ""
        )
        
        conversation_id = str(uuid.uuid4())[:8]
        
        return ChatResponse(
            response=response_text,
            language=request.language,
            timestamp=datetime.now(),
            conversation_id=conversation_id
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Medical consultation error: {str(e)}"
        )

@router.post("/analyze-text", response_model=AnalysisResponse)
async def analyze_medical_text(request: AnalysisRequest):
    """Analyze medical text (lab results, prescriptions, reports)"""
    try:
        analysis_data = grok_service.analyze_medical_text(
            text=request.text,
            context=request.context,
            language=request.language,
            analysis_type=request.analysis_type
        )
        
        # Medical disclaimer based on language
        if request.language == "ro":
            disclaimer = (
                "Această analiză este doar în scop informativ. "
                "Consultați întotdeauna profesioniști din sănătate calificați pentru sfaturi medicale."
            )
        else:
            disclaimer = (
                "This analysis is for informational purposes only. "
                "Always consult qualified healthcare professionals for medical advice."
            )
        
        return AnalysisResponse(
            summary=analysis_data["summary"],
            key_findings=analysis_data["key_findings"],
            recommendations=analysis_data["recommendations"],
            next_steps=analysis_data["next_steps"],
            urgency_level=analysis_data.get("urgency_level", "normal"),
            confidence_score=analysis_data.get("confidence_score", 0.8),
            disclaimer=disclaimer,
            language=request.language,
            timestamp=datetime.now()
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Medical text analysis error: {str(e)}"
        )

@router.post("/analyze-image", response_model=ImageAnalysisResponse)
async def analyze_medical_image(
    file: UploadFile = File(...),
    language: str = Form(default="en"),
    extract_text_only: bool = Form(default=False)
):
    """Analyze medical document images using Grok Vision"""
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    try:
        image_bytes = await file.read()
        extracted_text = grok_service.extract_text_from_image(image_bytes)

        if extract_text_only:
            return ImageAnalysisResponse(
                extracted_text=extracted_text,
                analysis=AnalysisResponse(
                    summary="Text extraction completed",
                    key_findings=[],
                    recommendations=[],
                    next_steps=["Review the extracted text", "Analyze if needed"],
                    urgency_level="normal",
                    confidence_score=0.8,
                    disclaimer="Text extraction only - no analysis performed",
                    language=language,
                    timestamp=datetime.now()
                ),
                ocr_confidence=0.85
            )

        # Analyze the extracted text
        analysis_data = grok_service.analyze_medical_text(
            text=extracted_text, 
            language=language
        )
        
        disclaimer = (
            "Această analiză este doar în scop informativ. "
            "Consultați întotdeauna profesioniști din sănătate calificați pentru sfaturi medicale."
        ) if language == "ro" else (
            "This analysis is for informational purposes only. "
            "Always consult qualified healthcare professionals for medical advice."
        )

        return ImageAnalysisResponse(
            extracted_text=extracted_text,
            analysis=AnalysisResponse(
                summary=analysis_data["summary"],
                key_findings=analysis_data["key_findings"],
                recommendations=analysis_data["recommendations"],
                next_steps=analysis_data["next_steps"],
                urgency_level=analysis_data.get("urgency_level", "normal"),
                confidence_score=analysis_data.get("confidence_score", 0.8),
                disclaimer=disclaimer,
                language=language,
                timestamp=datetime.now()
            ),
            ocr_confidence=0.85
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Image analysis error: {str(e)}"
        )

@router.post("/quick-symptoms")
async def quick_symptom_check(symptoms: str, language: str = "en"):
    """Quick symptom checker for common conditions"""
    try:
        if language == "ro":
            prompt = f"""
Analizează rapid următoarele simptome și oferă ghidare preliminară:
Simptome: {symptoms}

Furnizează:
1. Posibile cauze comune (non-diagnostice)
2. Semnale de alarmă care necesită atenție medicală urgentă
3. Măsuri de autoîngrijire sigure
4. Când să consulți un medic

IMPORTANT: Acest lucru NU înlocuiește consultația medicală.
"""
        else:
            prompt = f"""
Quickly analyze these symptoms and provide preliminary guidance:
Symptoms: {symptoms}

Provide:
1. Possible common causes (non-diagnostic)
2. Warning signs requiring urgent medical attention
3. Safe self-care measures
4. When to see a doctor

IMPORTANT: This does NOT replace medical consultation.
"""
        
        response = grok_service.generate_medical_response(
            message=prompt,
            language=language
        )
        
        return {
            "symptoms": symptoms,
            "guidance": response,
            "language": language,
            "timestamp": datetime.now(),
            "warning": "For emergency symptoms, call emergency services immediately!"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Symptom check error: {str(e)}"
        )
