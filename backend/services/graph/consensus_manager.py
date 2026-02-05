from typing import List
from synthai.backend.schemas import Claim, ConsensusType

class ConsensusManager:
    """
    Analyzes multiple claims for the same relationship to determine consensus.
    """
    @staticmethod
    def determine_consensus(claims: List[Claim]) -> ConsensusType:
        if not claims:
            return ConsensusType.SINGLE_SOURCE
        
        if len(claims) == 1:
            return ConsensusType.SINGLE_SOURCE
            
        relationships = [c.relationship.lower() for c in claims]
        
        has_increase = any("increase" in r or "improved" in r or "higher" in r for r in relationships)
        has_decrease = any("decrease" in r or "reduced" in r or "lower" in r for r in relationships)
        has_no_effect = any("no effect" in r or "no significant" in r for r in relationships)
        
        if (has_increase and has_decrease) or (has_increase and has_no_effect) or (has_decrease and has_no_effect):
            return ConsensusType.CONFLICT
            
        if has_increase or has_decrease or has_no_effect:
            return ConsensusType.AGREEMENT
            
        return ConsensusType.UNCERTAIN
