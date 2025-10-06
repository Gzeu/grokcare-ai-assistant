from tavily import TavilyClient
from app.config import settings
from typing import List, Dict, Any

class TavilyService:
    def __init__(self):
        self.client = TavilyClient(api_key=settings.tavily_api_key)
    
    def search_medical_research(self, query: str, max_results: int = 5, focus_area: str = "general") -> Dict[str, Any]:
        """Search medical research with Romanian medical institutions included"""
        try:
            # Enhance query based on focus area
            enhanced_query = self._enhance_query(query, focus_area)
            
            response = self.client.search(
                query=enhanced_query,
                search_depth="advanced",
                max_results=max_results,
                include_domains=[
                    # International medical sources
                    "pubmed.ncbi.nlm.nih.gov",
                    "nih.gov",
                    "who.int",
                    "cdc.gov",
                    "mayoclinic.org",
                    "webmd.com",
                    "healthline.com",
                    "medicalnewstoday.com",
                    "thelancet.com",
                    "bmj.com",
                    "nejm.org",
                    # Romanian medical sources
                    "ms.ro",  # Ministerul Sanatatii
                    "insp.gov.ro",  # Institutul National de Sanatate Publica
                    "colegiummedicum.ro",
                    "cmr.ro",  # Colegiul Medicilor din Romania
                    "farmacist.ro",
                    # European medical sources
                    "ema.europa.eu",  # European Medicines Agency
                    "ecdc.europa.eu"  # European Centre for Disease Prevention
                ],
                exclude_domains=[
                    "facebook.com",
                    "twitter.com",
                    "instagram.com",
                    "tiktok.com",
                    "reddit.com"
                ]
            )
            return response
        except Exception as e:
            raise Exception(f"Medical research search error: {str(e)}")
    
    def _enhance_query(self, query: str, focus_area: str) -> str:
        """Enhance search query based on focus area"""
        focus_keywords = {
            "treatment": "treatment therapy clinical guidelines",
            "diagnosis": "diagnosis symptoms clinical criteria",
            "prevention": "prevention prophylaxis risk factors",
            "general": "medical research evidence"
        }
        
        enhancement = focus_keywords.get(focus_area, focus_keywords["general"])
        return f"medical research {query} {enhancement}"
    
    def format_results(self, raw_results: Dict[str, Any], language: str = "en") -> List[Dict[str, Any]]:
        """Format and enhance search results"""
        formatted = []
        for result in raw_results.get("results", []):
            source_type = self._determine_source_type(result.get("url", ""))
            
            formatted_result = {
                "title": result.get("title", "Untitled"),
                "url": result.get("url", ""),
                "content": result.get("content", "")[:500] + "..." if len(result.get("content", "")) > 500 else result.get("content", ""),
                "score": result.get("score", 0.0),
                "source_type": source_type,
                "published_date": result.get("published_date")
            }
            formatted.append(formatted_result)
        
        return formatted
    
    def _determine_source_type(self, url: str) -> str:
        """Determine the type of medical source"""
        if any(domain in url for domain in ["pubmed", "nejm", "thelancet", "bmj"]):
            return "journal"
        elif any(domain in url for domain in ["who.int", "cdc.gov", "nih.gov", "ms.ro", "insp.gov.ro"]):
            return "government"
        elif any(domain in url for domain in ["mayoclinic", "webmd", "healthline"]):
            return "medical_site"
        else:
            return "other"
    
    def calculate_research_quality_score(self, results: List[Dict[str, Any]]) -> float:
        """Calculate quality score based on source types and scores"""
        if not results:
            return 0.0
        
        total_score = 0.0
        weight_sum = 0.0
        
        source_weights = {
            "journal": 1.0,
            "government": 0.9,
            "medical_site": 0.7,
            "other": 0.5
        }
        
        for result in results:
            weight = source_weights.get(result.get("source_type", "other"), 0.5)
            score = result.get("score", 0.0)
            total_score += score * weight
            weight_sum += weight
        
        return total_score / weight_sum if weight_sum > 0 else 0.0

# Singleton instance
tavily_service = TavilyService()
