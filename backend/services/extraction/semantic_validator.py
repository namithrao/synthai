import yaml
import os
from typing import Optional, List, Dict, Any
from synthai.backend.services.extraction.umls_client import UmlsClient
from pydantic import BaseModel

class ValidationResult(BaseModel):
    is_valid: bool
    cui: Optional[str] = None
    preferred_name: Optional[str] = None
    tui: Optional[str] = None
    reason: str = ""

class SemanticValidator:
    """
    Validates clinical variables using pure UMLS API (no Scispacy needed).
    """
    
    def __init__(self, config_path: str = "config/semantic_config.yaml"):
        # Load Config
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
            
        self.allowed_roots = set(self.config.get('allowed_roots', []))
        self.blocked_roots = set(self.config.get('blocked_roots', []))
        self.conditional_roots = self.config.get('conditional_roots', {})
        
        self.umls_client = UmlsClient()

    def validate(self, variable_name: str) -> ValidationResult:
        """
        Validates if a variable is clinically relevant based on its UMLS Semantic Type.
        Uses UMLS API search for entity linking.
        """
        if not self.umls_client.api_key:
            return ValidationResult(is_valid=True, reason="No API key, skipping validation.")

        # 1. Search for CUI via API
        cui = self.umls_client.search(variable_name)
        if not cui:
            return ValidationResult(is_valid=False, reason="No matching CUI found in UMLS.")

        # 2. Get Semantic Types (TUIs)
        tuis = self.umls_client.get_semantic_types(cui)
        if not tuis:
            return ValidationResult(is_valid=False, cui=cui, reason="No Semantic Types found for CUI.")
            
        # Use first TUI for primary check
        tui = tuis[0]
        
        # 3. Check against Config
        is_allowed = tui in self.allowed_roots
        is_blocked = tui in self.blocked_roots
        
        # Handle Conditional
        if tui in self.conditional_roots:
            keywords = self.conditional_roots[tui].get('keywords', [])
            if any(k.lower() in variable_name.lower() for k in keywords):
                is_allowed = True
            else:
                return ValidationResult(is_valid=False, cui=cui, tui=tui, reason=f"Conditional TUI {tui} failed keyword check.")

        if is_blocked:
            return ValidationResult(is_valid=False, cui=cui, tui=tui, reason=f"TUI {tui} is explicitly blocked.")
            
        if not is_allowed:
            return ValidationResult(is_valid=False, cui=cui, tui=tui, reason=f"TUI {tui} is not in allowed roots.")

        # 4. Get Preferred Name
        preferred_name = self.umls_client.get_preferred_label(cui) or variable_name
        
        return ValidationResult(
            is_valid=True,
            cui=cui,
            preferred_name=preferred_name,
            tui=tui,
            reason="Validated successfully."
        )