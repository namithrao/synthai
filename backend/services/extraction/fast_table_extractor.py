import os
import json
import re
import anthropic
from typing import List, Optional
from synthai.backend.schemas import ExtractionResult, PICO
from dotenv import load_dotenv

load_dotenv()

class FastTableExtractor:
    """
    Uses Anthropic Claude 3.5 Haiku to extract variables from XML Table text.
    Fast, reliable, and higher rate limits than Gemini Free Tier.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if self.api_key:
            self.client = anthropic.Anthropic(api_key=self.api_key)
        else:
            self.client = None

    def extract(self, text_content: str, caption: str, pico: Optional[PICO] = None) -> List[ExtractionResult]:
        if not self.client:
            print("    [FastTableExtractor] No Anthropic API key found. Skipping.")
            return []

        pico_context = f"P: {pico.population}, I: {pico.intervention}, C: {pico.comparison}, O: {pico.outcome}" if pico else "General clinical data."
        
        prompt = f"""Extract clinical variables from this medical table.
Research Context: {pico_context}
Table Caption: {caption}
Table Data (Markdown):
{text_content}

Return ONLY a JSON list of objects with these keys: 
variable_name, value, unit, cohort_group, p_value, attributes (dict), relationships (list)."""

        try:
            message = self.client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=2048,
                temperature=0,
                system="You are a medical data extraction expert. Respond ONLY with valid JSON.",
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return self._parse_json(message.content[0].text)
        except Exception as e:
            print(f"    [FastTableExtractor] Anthropic API Error: {e}")
            return []

    def _parse_json(self, text: str) -> List[ExtractionResult]:
        try:
            # Clean up the response text to find the JSON list
            json_match = re.search(r'\[.*\]', text, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                results = []
                for item in data:
                    if "variable_name" in item:
                        # Ensure optional fields exist for Pydantic
                        if "attributes" not in item: item["attributes"] = {}
                        if "relationships" not in item: item["relationships"] = []
                        results.append(ExtractionResult(**item))
                return results
        except Exception as e:
            print(f"    [FastTableExtractor] JSON Parse Error: {e}")
        return []
