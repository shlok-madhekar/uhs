"""
Medicine Search Module

A comprehensive medicine information system that combines:
- RxNorm API for authoritative drug data from NIH/NLM
- Hack Club AI for intelligent search and result interpretation

Features:
- Search medicines by name, ingredient, or description
- Get detailed medicine information including dosage, classification
- AI-powered search suggestions and result formatting
- Error handling and validation

Author: Medicine Search System
Version: 1.0.0
"""

import requests
import json
import re
import time
from typing import Dict, List, Optional, Union
from dataclasses import dataclass
from urllib.parse import quote


@dataclass
class MedicineInfo:
    """Data class for structured medicine information"""
    rxcui: str
    name: str
    generic_name: Optional[str] = None
    brand_names: List[str] = None
    strength: Optional[str] = None
    dosage_form: Optional[str] = None
    route: Optional[str] = None
    classification: Optional[str] = None
    ingredient: Optional[str] = None
    ndc_codes: List[str] = None

    def __post_init__(self):
        if self.brand_names is None:
            self.brand_names = []
        if self.ndc_codes is None:
            self.ndc_codes = []

    def to_dict(self) -> Dict:
        """Convert to properly formatted dictionary"""
        return {
            'rxcui': self.rxcui,
            'name': self.name.title() if self.name else '',
            'generic_name': self.generic_name.title() if self.generic_name else None,
            'brand_names': [self._clean_brand_name(brand) for brand in self.brand_names[:5]] if self.brand_names else [],
            'strength': self._extract_strength(self.strength or self.generic_name or self.name),
            'dosage_form': self._extract_dosage_form(self.dosage_form or self.generic_name or self.name),
            'route': self._extract_route(self.route or self.generic_name or self.name),
            'ingredient': self.ingredient.title() if self.ingredient else None,
            'ndc_codes': self.ndc_codes[:3] if self.ndc_codes else []
        }

    def _clean_brand_name(self, brand_name: str) -> str:
        """Clean and format brand name"""
        if not brand_name:
            return ""

        # Remove dosage info from brand names
        cleaned = re.sub(r'\d+(\.\d+)?\s*(mg|mcg|ml|%|units?)\b', '', brand_name, flags=re.IGNORECASE)
        cleaned = re.sub(r'\[.*?\]', '', cleaned)  # Remove brackets
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()  # Normalize whitespace

        return cleaned.title() if cleaned else brand_name

    def _extract_strength(self, text: str) -> Optional[str]:
        """Extract strength from text"""
        if not text:
            return None

        # Look for strength patterns
        strength_patterns = [
            r'(\d+(?:\.\d+)?\s*(?:mg|mcg|g|ml|%|units?|unt)(?:/ml|/mg)?)',
            r'(\d+(?:\.\d+)?\s*(?:milligram|microgram|gram|milliliter|unit)s?)'
        ]

        for pattern in strength_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        return None

    def _extract_dosage_form(self, text: str) -> Optional[str]:
        """Extract dosage form from text"""
        if not text:
            return None

        forms = [
            'tablet', 'capsule', 'injection', 'cream', 'gel', 'solution',
            'suspension', 'powder', 'liquid', 'syrup', 'drops', 'spray',
            'patch', 'suppository', 'lozenge', 'gum', 'inhaler', 'nebulizer'
        ]

        text_lower = text.lower()
        for form in forms:
            if form in text_lower:
                return form.title()

        # Look for "oral" forms
        if 'oral' in text_lower:
            if 'tablet' in text_lower:
                return 'Oral Tablet'
            elif 'capsule' in text_lower:
                return 'Oral Capsule'
            elif 'solution' in text_lower or 'liquid' in text_lower:
                return 'Oral Solution'
            else:
                return 'Oral'

        return None

    def _extract_route(self, text: str) -> Optional[str]:
        """Extract route of administration from text"""
        if not text:
            return None

        routes = [
            ('oral', 'Oral'),
            ('topical', 'Topical'),
            ('intravenous', 'Intravenous'),
            ('intramuscular', 'Intramuscular'),
            ('subcutaneous', 'Subcutaneous'),
            ('inhalation', 'Inhalation'),
            ('rectal', 'Rectal'),
            ('nasal', 'Nasal'),
            ('ophthalmic', 'Ophthalmic'),
            ('otic', 'Otic')
        ]

        text_lower = text.lower()
        for route_key, route_name in routes:
            if route_key in text_lower:
                return route_name

        return None


class MedicineSearchError(Exception):
    """Custom exception for medicine search errors"""
    pass


class SymptomToMedicineAI:
    """AI assistant for converting symptoms to medicine recommendations"""

    def __init__(self):
        self.base_url = "https://ai.hackclub.com/chat/completions"
        self.escape_marker = "|||MEDICINE|||"

    def get_medicine_for_symptom(self, symptom: str) -> str:
        """
        Convert a symptom to a medicine recommendation using AI

        Args:
            symptom: The symptom or condition (e.g., "headache", "sore throat")

        Returns:
            Medicine name or empty string if no recommendation
        """
        if not symptom or not symptom.strip():
            return ""

        # Create a focused prompt for medicine recommendation
        prompt = f"""
You are a medical assistant. Recommend ONE over-the-counter medicine for this symptom.

SYMPTOM: "{symptom.strip()}"

Guidelines:
- Headache/pain/fever → ibuprofen, acetaminophen, or aspirin
- Sore throat → ibuprofen or acetaminophen
- Cold/flu symptoms → acetaminophen or ibuprofen
- Allergies → loratadine, cetirizine, or diphenhydramine
- Stomach upset → bismuth subsalicylate or calcium carbonate
- Heartburn → omeprazole or calcium carbonate
- Cough → dextromethorphan

Respond with just the generic medicine name followed by {self.escape_marker}MEDICINE_NAME{self.escape_marker}

Example: "For headaches, try ibuprofen. {self.escape_marker}ibuprofen{self.escape_marker}"
"""

        try:
            payload = {
                "model": "qwen/qwen3-32b",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 150,
                "temperature": 0.1
            }

            response = requests.post(
                self.base_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=15
            )

            if response.status_code == 200:
                result = response.json()
                ai_response = result['choices'][0]['message']['content'].strip()
                return self._extract_medicine_name(ai_response)
            else:
                print(f"AI request failed with status: {response.status_code}")
                return ""

        except Exception as e:
            print(f"Error making AI request: {e}")
            return ""

    def _extract_medicine_name(self, response: str) -> str:
        """Extract medicine name from AI response"""
        try:
            # Look for the escape marker pattern
            pattern = f"{re.escape(self.escape_marker)}([^{re.escape(self.escape_marker)}]+){re.escape(self.escape_marker)}"
            matches = re.findall(pattern, response)

            if matches:
                medicine_name = matches[-1].strip().lower()
                # Clean up the medicine name
                medicine_name = re.sub(r'[^\w\s-]', '', medicine_name)
                medicine_name = ' '.join(medicine_name.split())
                return medicine_name if medicine_name != "none" else ""

            # Fallback: look for common medicine names
            common_medicines = [
                'ibuprofen', 'acetaminophen', 'aspirin', 'naproxen',
                'loratadine', 'cetirizine', 'diphenhydramine',
                'dextromethorphan', 'bismuth subsalicylate', 'omeprazole',
                'calcium carbonate', 'simethicone'
            ]

            response_lower = response.lower()
            for medicine in common_medicines:
                if medicine in response_lower:
                    return medicine

            return ""

        except Exception as e:
            print(f"Error extracting medicine name: {e}")
            return ""

    def search_medicine_by_symptom(self, symptom: str, limit: int = 3) -> Dict:
        """
        Complete pipeline: symptom → AI recommendation → database search

        Args:
            symptom: The symptom to search for
            limit: Maximum number of medicine results to return

        Returns:
            Dictionary with symptom, recommendation, and medicine results
        """
        # Get AI recommendation
        recommended_medicine = self.get_medicine_for_symptom(symptom)

        if not recommended_medicine:
            return {
                "symptom": symptom,
                "ai_recommendation": None,
                "medicines": [],
                "count": 0,
                "status": "no_recommendation",
                "message": "AI could not recommend a medicine for this symptom"
            }

        # Search medicine database
        try:
            searcher = MedicineSearch()
            medicine_results = searcher.search_medicine(recommended_medicine, limit=limit)
            medicine_dicts = [med.to_dict() for med in medicine_results]

            return {
                "symptom": symptom,
                "ai_recommendation": recommended_medicine,
                "medicines": medicine_dicts,
                "count": len(medicine_dicts),
                "status": "success" if medicine_dicts else "no_database_results",
                "message": f"Found {len(medicine_dicts)} medicine(s) for symptom '{symptom}'"
            }

        except Exception as e:
            return {
                "symptom": symptom,
                "ai_recommendation": recommended_medicine,
                "medicines": [],
                "count": 0,
                "status": "database_error",
                "error": str(e)
            }


class MedicineSearch:
    """
    Main class for medicine search functionality
    """

    def __init__(self):
        self.rxnorm_base_url = "https://rxnav.nlm.nih.gov/REST"
        self.ai_base_url = "https://ai.hackclub.com/chat/completions"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Medicine-Search-Module/1.0.0'
        })

    def _make_ai_request(self, prompt: str, model: str = "qwen/qwen3-32b") -> str:
        """
        Make request to Hack Club AI service

        Args:
            prompt: The prompt to send to AI
            model: AI model to use

        Returns:
            AI response text
        """
        try:
            payload = {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 500,
                "temperature": 0.3
            }

            response = self.session.post(
                self.ai_base_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            response.raise_for_status()

            result = response.json()
            return result['choices'][0]['message']['content'].strip()

        except Exception as e:
            print(f"AI request failed: {e}")
            return ""

    def _make_rxnorm_request(self, endpoint: str, params: Dict = None) -> Dict:
        """
        Make request to RxNorm API

        Args:
            endpoint: API endpoint path
            params: Query parameters

        Returns:
            JSON response as dictionary
        """
        try:
            url = f"{self.rxnorm_base_url}/{endpoint}"
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()

        except requests.RequestException as e:
            raise MedicineSearchError(f"RxNorm API request failed: {e}")

    def _clean_search_term(self, term: str) -> str:
        """Clean and normalize search term"""
        # Remove special characters but keep spaces and hyphens
        cleaned = re.sub(r'[^\w\s-]', '', term.strip())
        # Normalize whitespace
        cleaned = ' '.join(cleaned.split())
        return cleaned

    def _enhance_search_with_ai(self, query: str) -> List[str]:
        """
        Use AI to enhance search query and suggest alternative terms

        Args:
            query: Original search query

        Returns:
            List of search terms to try
        """
        prompt = f"""
        I need to search for medicine information. The user searched for: "{query}"

        Please help me generate the best search terms for a medicine database.
        Consider:
        - Generic names vs brand names
        - Common misspellings or variations
        - Active ingredients
        - Alternative names

        Return only a comma-separated list of 3-5 search terms, starting with the most likely correct term.
        Focus on medication names, not descriptions.

        Example: "ibuprofen, advil, motrin"
        """

        ai_response = self._make_ai_request(prompt)
        if ai_response:
            # Parse the comma-separated terms
            terms = [term.strip() for term in ai_response.split(',')]
            # Add original query if not in list
            if query.lower() not in [t.lower() for t in terms]:
                terms.insert(0, query)
            return terms[:5]  # Limit to 5 terms
        else:
            return [query]

    def search_medicine(self, query: str, limit: int = 10) -> List[MedicineInfo]:
        """
        Search for medicines by name or description

        Args:
            query: Search query (medicine name, ingredient, etc.)
            limit: Maximum number of results to return

        Returns:
            List of MedicineInfo objects
        """
        if not query or not query.strip():
            raise MedicineSearchError("Search query cannot be empty")

        query = self._clean_search_term(query)

        # Use AI to enhance search terms
        search_terms = self._enhance_search_with_ai(query)

        all_results = []
        seen_rxcuis = set()

        for term in search_terms:
            try:
                # Search by approximate match first
                response = self._make_rxnorm_request(
                    "approximateTerm.json",
                    {"term": term, "maxEntries": limit}
                )

                if "approximateGroup" in response and "candidate" in response["approximateGroup"]:
                    candidates = response["approximateGroup"]["candidate"]
                    if not isinstance(candidates, list):
                        candidates = [candidates]

                    for candidate in candidates:
                        rxcui = candidate.get("rxcui")
                        if rxcui and rxcui not in seen_rxcuis:
                            seen_rxcuis.add(rxcui)
                            medicine_info = self._get_detailed_info(rxcui)
                            if medicine_info:
                                all_results.append(medicine_info)

                # If we have enough results, break
                if len(all_results) >= limit:
                    break

            except Exception as e:
                print(f"Error searching with term '{term}': {e}")
                continue

        # If no results from approximate search, try exact string search
        if not all_results:
            try:
                response = self._make_rxnorm_request(
                    "rxcui.json",
                    {"name": query}
                )

                if "idGroup" in response and "rxnormId" in response["idGroup"]:
                    rxcuis = response["idGroup"]["rxnormId"]
                    if not isinstance(rxcuis, list):
                        rxcuis = [rxcuis]

                    for rxcui in rxcuis[:limit]:
                        medicine_info = self._get_detailed_info(rxcui)
                        if medicine_info:
                            all_results.append(medicine_info)

            except Exception as e:
                print(f"Error in exact search: {e}")

        return all_results[:limit]

    def _get_detailed_info(self, rxcui: str) -> Optional[MedicineInfo]:
        """
        Get detailed information for a specific RXCUI

        Args:
            rxcui: RxNorm concept unique identifier

        Returns:
            MedicineInfo object or None if error
        """
        try:
            # Get basic properties
            props_response = self._make_rxnorm_request(f"rxcui/{rxcui}/properties.json")

            if "properties" not in props_response:
                return None

            props = props_response["properties"]
            name = props.get("name", "")

            # Get all related information
            related_response = self._make_rxnorm_request(f"rxcui/{rxcui}/allrelated.json")

            # Parse related information with better organization
            brand_names = set()
            generic_name = None
            ingredient = None

            if "allRelatedGroup" in related_response:
                related_group = related_response["allRelatedGroup"]

                # Extract different types of related concepts
                if "conceptGroup" in related_group:
                    concept_groups = related_group["conceptGroup"]
                    if not isinstance(concept_groups, list):
                        concept_groups = [concept_groups]

                    for group in concept_groups:
                        tty = group.get("tty", "")
                        if "conceptProperties" in group:
                            concepts = group["conceptProperties"]
                            if not isinstance(concepts, list):
                                concepts = [concepts]

                            for concept in concepts:
                                concept_name = concept.get("name", "")

                                # Categorize by term type with better filtering
                                if tty == "BN":  # Brand Name
                                    clean_brand = self._extract_brand_name(concept_name)
                                    if clean_brand:
                                        brand_names.add(clean_brand)
                                elif tty == "IN":  # Ingredient
                                    ingredient = concept_name
                                elif tty == "SCD":  # Semantic Clinical Drug
                                    if not generic_name and len(concept_name) < 200:  # Avoid overly long names
                                        generic_name = concept_name
                                elif tty in ["SBD", "GPCK", "BPCK"]:  # Branded forms
                                    clean_brand = self._extract_brand_name(concept_name)
                                    if clean_brand:
                                        brand_names.add(clean_brand)

            # Try to get NDC codes
            ndc_codes = []
            try:
                ndc_response = self._make_rxnorm_request(f"rxcui/{rxcui}/ndcs.json")
                if "ndcGroup" in ndc_response and "ndcList" in ndc_response["ndcGroup"]:
                    ndc_list = ndc_response["ndcGroup"]["ndcList"]["ndc"]
                    if isinstance(ndc_list, list):
                        ndc_codes = ndc_list[:3]  # Limit to 3 NDCs
                    else:
                        ndc_codes = [ndc_list]
            except:
                pass  # NDCs not available for all drugs

            return MedicineInfo(
                rxcui=rxcui,
                name=name,
                generic_name=generic_name,
                brand_names=list(brand_names)[:5],  # Convert set to list, limit to 5
                strength=None,  # Will be extracted in to_dict()
                dosage_form=None,  # Will be extracted in to_dict()
                route=None,  # Will be extracted in to_dict()
                ingredient=ingredient,
                ndc_codes=ndc_codes
            )

        except Exception as e:
            print(f"Error getting detailed info for RXCUI {rxcui}: {e}")
            return None

    def _extract_brand_name(self, full_name: str) -> Optional[str]:
        """Extract clean brand name from full medication name"""
        if not full_name:
            return None

        # Look for brand names in brackets
        bracket_match = re.search(r'\[([^\]]+)\]', full_name)
        if bracket_match:
            brand = bracket_match.group(1).strip()
            # Filter out generic-sounding names
            if not re.search(r'\d+\s*(mg|mcg|ml)', brand, re.IGNORECASE):
                return brand

        # If no brackets, try to extract from the beginning if it's a known brand pattern
        words = full_name.split()
        if words and len(words[0]) > 2 and not any(char.isdigit() for char in words[0]):
            # Check if first word looks like a brand name (capitalized, no numbers)
            if words[0][0].isupper() and not re.search(r'\d', words[0]):
                return words[0]

        return None

    def get_medicine_by_rxcui(self, rxcui: str) -> Optional[MedicineInfo]:
        """
        Get medicine information by RXCUI

        Args:
            rxcui: RxNorm concept unique identifier

        Returns:
            MedicineInfo object or None
        """
        return self._get_detailed_info(rxcui)

    def format_results_with_ai(self, results: List[MedicineInfo], query: str) -> str:
        """
        Use AI to format search results in a user-friendly way

        Args:
            results: List of MedicineInfo objects
            query: Original search query

        Returns:
            Formatted string with medicine information
        """
        if not results:
            return f"No medicines found for '{query}'. Please try a different search term."

        # Prepare properly formatted data for AI
        medicines_data = [med.to_dict() for med in results]

        prompt = f"""
        Format this medicine search information in a clear, user-friendly way.
        User searched for: "{query}"

        Medicine data: {json.dumps(medicines_data, indent=2)}

        Please format this as a clean, readable summary that includes:
        - Medicine names (generic and brand)
        - Strength and dosage form where available
        - Main active ingredients
        - Keep it concise but informative

        Use bullet points and clear sections. Don't include technical codes.
        """

        ai_response = self._make_ai_request(prompt)
        if ai_response:
            return ai_response
        else:
            # Improved fallback formatting
            formatted = f"Search results for '{query}':\n\n"
            for i, med in enumerate(results, 1):
                med_dict = med.to_dict()
                formatted += f"{i}. **{med_dict['name']}**\n"

                if med_dict['generic_name']:
                    formatted += f"   • Generic: {med_dict['generic_name']}\n"
                if med_dict['ingredient']:
                    formatted += f"   • Active Ingredient: {med_dict['ingredient']}\n"
                if med_dict['strength']:
                    formatted += f"   • Strength: {med_dict['strength']}\n"
                if med_dict['dosage_form']:
                    formatted += f"   • Form: {med_dict['dosage_form']}\n"
                if med_dict['route']:
                    formatted += f"   • Route: {med_dict['route']}\n"
                if med_dict['brand_names']:
                    formatted += f"   • Brands: {', '.join(med_dict['brand_names'][:3])}\n"
                formatted += "\n"

            return formatted


# Convenience function for easy importing
def search_medicine(query: str, limit: int = 5) -> List[MedicineInfo]:
    """
    Convenience function to search for medicines

    Args:
        query: Search query
        limit: Maximum results to return

    Returns:
        List of MedicineInfo objects
    """
    searcher = MedicineSearch()
    return searcher.search_medicine(query, limit)


def get_formatted_results(query: str, limit: int = 5) -> str:
    """
    Get search results formatted by AI

    Args:
        query: Search query
        limit: Maximum results to return

    Returns:
        Formatted string with results
    """
    searcher = MedicineSearch()
    results = searcher.search_medicine(query, limit)
    return searcher.format_results_with_ai(results, query)

def get_json_results(query: str, limit: int = 5) -> List[Dict]:
    """
    Get search results as properly formatted JSON

    Args:
        query: Search query
        limit: Maximum results to return

    Returns:
        List of medicine dictionaries
    """
    searcher = MedicineSearch()
    results = searcher.search_medicine(query, limit)
    return [med.to_dict() for med in results]


def search_by_symptom(symptom: str, limit: int = 3) -> Dict:
    """
    Convenience function to search medicines by symptom

    Args:
        symptom: The symptom or condition
        limit: Maximum results to return

    Returns:
        Dictionary with complete symptom-to-medicine results
    """
    ai_assistant = SymptomToMedicineAI()
    return ai_assistant.search_medicine_by_symptom(symptom, limit)


# Example usage and testing functions
def demo_search():
    """Demonstration of the medicine search functionality"""
    searcher = MedicineSearch()

    test_queries = ["ibuprofen", "aspirin", "insulin", "amoxicillin"]

    for query in test_queries:
        print(f"\n{'='*50}")
        print(f"Searching for: {query}")
        print('='*50)

        try:
            results = searcher.search_medicine(query, limit=3)
            formatted = searcher.format_results_with_ai(results, query)
            print(formatted)
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    # Run demo if module is executed directly
    demo_search()
