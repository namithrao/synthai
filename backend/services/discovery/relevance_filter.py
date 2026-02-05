import os
import json
import re
import anthropic
from typing import Optional
from synthai.backend.schemas import PaperMetadata, RelevanceResult
from dotenv import load_dotenv

load_dotenv()

class RelevanceFilter:
    """
    Critic agent that evaluates the relevance of a paper's abstract 
    against the research hypothesis.
    Uses Anthropic Claude.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            print("Warning: ANTHROPIC_API_KEY not found. RelevanceFilter will use mock mode.")
            self.client = None
        else:
            self.client = anthropic.Anthropic(api_key=self.api_key)

    def evaluate(self, hypothesis: str, paper: PaperMetadata) -> RelevanceResult:
        """
        Evaluates a paper's relevance using Claude.
        """
        if not self.client:
            return self._mock_evaluate(hypothesis, paper)
            
        prompt = f"""
        Research Hypothesis: {hypothesis}
        
        Paper Title: {paper.title}
        Paper Abstract: {paper.abstract}
        
        Evaluate if this paper is highly relevant for extracting data points (variables, means, standard deviations, correlations) 
        that would help test the given hypothesis.
        
        Respond ONLY with a JSON object in this format:
        {{
            "pmcid": "{paper.pmcid}",
            "is_relevant": true/false,
            "reason": "Brief explanation",
            "confidence_score": 0.0 to 1.0
        }}
        """
        
        try:
            message = self.client.messages.create(
                model="claude-3-7-sonnet-20250219",
                max_tokens=1000,
                temperature=0,
                system="You are a medical research assistant specializing in clinical data extraction.",
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            content = message.content[0].text
            
            # Extract JSON
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                result_data = json.loads(json_match.group())
                return RelevanceResult(**result_data)
            else:
                return RelevanceResult(**json.loads(content))
                
        except Exception as e:
            print(f"Error calling Anthropic for Relevance: {e}")
            return self._mock_evaluate(hypothesis, paper)

    def _mock_evaluate(self, hypothesis: str, paper: PaperMetadata) -> RelevanceResult:
        """
        Fallback mock evaluation logic.
        """
        hypothesis_words = set(hypothesis.lower().split())
        abstract_words = set(paper.abstract.lower().split())
        
        intersection = hypothesis_words.intersection(abstract_words)
        is_relevant = len(intersection) > 2
        
        return RelevanceResult(
            pmcid=paper.pmcid or "unknown",
            is_relevant=is_relevant,
            reason="Mock evaluation based on keyword overlap." if is_relevant else "Low keyword overlap in mock mode.",
            confidence_score=0.5
        )
