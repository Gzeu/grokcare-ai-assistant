from openai import OpenAI
from app.config import settings, load_grok_client, load_grok_vision_client
import base64
import json
from typing import Optional, Dict, Any

class GrokService:
    def __init__(self):
        self.client = load_grok_client()
        self.vision_client = load_grok_vision_client()
    
    def generate_medical_response(self, message: str, language: str = "en", context: str = "") -> str:
        """Generate medical assistant response using Grok AI"""
        try:
            if language == "ro":
                system_message = """
Ești GroqCare AI, un asistent medical AI pentru România și regiunea balcanică.

Responsabilitățile tale:
- Furnizezi informații medicale precise și bazate pe dovezi
- Explici concepte medicale în termeni simpli
- Recomanzi întotdeauna consultarea profesioniștilor din sănătate calificați
- Ești sensibil cultural la contextul românesc și regional
- Menționezi când este necesar să consulte medici de urgență

IMPORTANT: NU ești medic. Nu dai niciodată diagnostice definitive.
Răspunde în română, clar și empatic.
"""
            else:
                system_message = """
You are GroqCare AI, a medical AI assistant for Romania and the Balkan region.

Your responsibilities:
- Provide accurate, evidence-based medical information
- Explain medical concepts in simple terms
- Always recommend consulting qualified healthcare professionals
- Be culturally sensitive to the Romanian and regional context
- Indicate when emergency medical consultation is needed

IMPORTANT: You are NOT a doctor. Never provide definitive diagnoses.
Respond clearly and empathetically.
"""
            
            full_context = f"Context: {context}\n\nUser question: {message}" if context else message
            
            completion = self.client.chat.completions.create(
                model=settings.grok_model,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": full_context}
                ],
                temperature=settings.temperature,
                max_tokens=settings.max_tokens,
                top_p=0.9,
                frequency_penalty=0.1,
                presence_penalty=0.1
            )
            
            return completion.choices[0].message.content
            
        except Exception as e:
            raise Exception(f"Grok AI response error: {str(e)}")
    
    def extract_text_from_image(self, image_bytes: bytes) -> str:
        """Extract text from medical document images using Grok Vision"""
        try:
            # Convert image to base64
            image_b64 = base64.b64encode(image_bytes).decode('utf-8')
            
            extraction_prompt = """You are a medical text extractor. Extract ALL text from this medical document/record.

Include:
- Patient information
- Test results
- Doctor's notes
- Prescriptions
- Dates and measurements
- Any handwritten text

Format the output clearly and preserve the structure. If text is unclear, indicate with [unclear].

Extract all text now:"""
            
            completion = self.vision_client.chat.completions.create(
                model=settings.grok_model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": extraction_prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{image_b64}"
                                }
                            }
                        ]
                    }
                ],
                temperature=0.3,
                max_tokens=settings.max_tokens
            )
            
            return completion.choices[0].message.content
            
        except Exception as e:
            # Fallback message if vision is not available
            return f"Text extraction temporarily unavailable. Error: {str(e)}. Please try again later or input text manually."
    
    def analyze_medical_text(self, text: str, context: str = "", language: str = "en", analysis_type: str = "general") -> Dict[str, Any]:
        """Analyze medical text and return structured analysis"""
        try:
            if language == "ro":
                analysis_prompt = f"""
Analizează următorul text medical și furnizează o analiză structurată în format JSON:

Tip analiză: {analysis_type}
Text medical: {text}
Context adițional: {context if context else "Nu este furnizat context adițional"}

Furnizează răspunsul în următorul format JSON exact:
{{
    "summary": "Rezumat scurt al constatărilor",
    "key_findings": ["Lista cu observații importante"],
    "recommendations": ["Lista cu recomandări de sănătate"],
    "next_steps": ["Lista cu acțiuni sugerate"],
    "urgency_level": "normal",
    "confidence_score": 0.85
}}

Răspunde DOAR cu JSON valid, fără text adițional.
"""
            else:
                analysis_prompt = f"""
Analyze the following medical text and provide a structured analysis in JSON format:

Analysis type: {analysis_type}
Medical text: {text}
Additional context: {context if context else "No additional context provided"}

Provide the response in this exact JSON format:
{{
    "summary": "Brief overview of findings",
    "key_findings": ["List of important observations"],
    "recommendations": ["List of health recommendations"],
    "next_steps": ["List of suggested actions"],
    "urgency_level": "normal",
    "confidence_score": 0.85
}}

Respond ONLY with valid JSON, no additional text.
"""
            
            completion = self.client.chat.completions.create(
                model=settings.grok_model,
                messages=[
                    {"role": "system", "content": "You are a medical analysis AI. Always respond with valid JSON format only."},
                    {"role": "user", "content": analysis_prompt}
                ],
                temperature=0.3,  # Lower temperature for more consistent JSON output
                max_tokens=settings.max_tokens
            )
            
            response_text = completion.choices[0].message.content.strip()
            
            # Try to parse JSON
            try:
                return json.loads(response_text)
            except json.JSONDecodeError:
                # Fallback if JSON parsing fails
                return {
                    "summary": f"Analysis completed: {response_text[:200]}...",
                    "key_findings": ["Analysis was performed but requires manual review"],
                    "recommendations": ["Consult with a healthcare professional for detailed interpretation"],
                    "next_steps": ["Schedule appointment with your doctor", "Keep this record for your medical history"],
                    "urgency_level": "normal",
                    "confidence_score": 0.7
                }
                
        except Exception as e:
            raise Exception(f"Medical text analysis error: {str(e)}")

# Singleton instance
grok_service = GrokService()
