import os
import json
import re
import anthropic
from typing import Optional
from synthai.backend.schemas import PICO
from dotenv import load_dotenv

load_dotenv()

class PICODecomposer:
    """
    Decomposes natural language hypotheses into PICO components using Anthropic Claude.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            print("Warning: ANTHROPIC_API_KEY not found. PICODecomposer will use mock mode.")
            self.client = None
        else:
            self.client = anthropic.Anthropic(api_key=self.api_key)

    def decompose(self, hypothesis: str) -> PICO:
        """
        Decomposes hypothesis into Population, Intervention, Comparison, and Outcome.
        """
        if not self.client:
            return self._mock_decompose(hypothesis)
            
        prompt = f"""
        Break down the following clinical research hypothesis into PICO components (Population, Intervention, Comparison, Outcome).
        
        Hypothesis: {hypothesis}
        
        Respond ONLY with a JSON object in this format:
        {{
            "population": "...",
            "intervention": "...",
            "comparison": "...",
            "outcome": "..."
        }}
        
        If a component is missing, return an empty string for that field.
        """
        
        try:
            message = self.client.messages.create(
                model="claude-3-7-sonnet-20250219",
                max_tokens=1000,
                temperature=0,
                system="You are a medical research assistant specializing in hypothesis structuring. Respond ONLY with valid JSON.",
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            content = message.content[0].text
            
            # Extract JSON
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                result_data = json.loads(json_match.group())
                # Ensure all keys exist
                return PICO(
                    population=result_data.get("population", ""),
                    intervention=result_data.get("intervention", ""),
                    comparison=result_data.get("comparison", ""),
                    outcome=result_data.get("outcome", "")
                )
            else:
                return self._mock_decompose(hypothesis)
                
        except Exception as e:
            print(f"Error calling Anthropic for PICO: {e}")
            return self._mock_decompose(hypothesis)

    def _mock_decompose(self, hypothesis: str) -> PICO:
        """
        Fallback mock decomposition.
        """
        if "distal femur" in hypothesis.lower():
            return PICO(
                population="distal femur fractures",
                intervention="dual plating",
                comparison="lateral plating",
                outcome="time to weight bearing"
            )
        return PICO(population=hypothesis)

    def normalize_variable_name(self, raw_name: str) -> str:
        """
        Uses AI to normalize a variable name to a consistent slug for merging.
        Example: "Time to bone union" -> "bone_union_time"
        """
        if not self.client:
            return raw_name.lower().replace(" ", "_")
            
        prompt = f"Convert this clinical variable name into a short, consistent, lowercase snake_case slug: '{raw_name}'. Return ONLY the slug."
        
        try:
            message = self.client.messages.create(
                model="claude-3-7-sonnet-20250219",
                max_tokens=20,
                temperature=0,
                messages=[{"role": "user", "content": prompt}]
            )
            return message.content[0].text.strip().lower()
        except:
            return raw_name.lower().replace(" ", "_")
