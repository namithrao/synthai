from typing import List, Dict, Optional
from synthai.backend.services.extraction.semantic_validator import SemanticValidator

class RelationshipManager:
    def __init__(self, validator: SemanticValidator):
        self.validator = validator
        
    def extract_claims(self, source_variable: str, relationship_text: str) -> List[Dict]:
        """
        Parses a relationship string to identify target entities and form claims.
        """
        if not self.validator.nlp:
            return []
            
        doc = self.validator.nlp(relationship_text)
        claims = []
        
        for ent in doc.ents:
            res = self.validator.validate(ent.text)
            
            if res.is_valid and res.cui:
                if ent.text.lower() in source_variable.lower():
                    continue
                    
                claims.append({
                    "target_cui": res.cui,
                    "target_name": res.preferred_name,
                    "relationship_text": relationship_text
                })
                
        return claims
