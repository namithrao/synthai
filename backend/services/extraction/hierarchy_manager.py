import re
from typing import List, Optional, Tuple
from synthai.backend.schemas import ExtractionResult

class HierarchyManager:
    """
    Reconstructs hierarchical relationships in extracted variables using 
    visual indentation, data types, and semantic patterns.
    """

    def normalize(self, results: List[ExtractionResult], raw_text: str = "") -> List[ExtractionResult]:
        """
        Main entry point. Groups categories under parents.
        
        Args:
            results: Flat list of extracted variables from MedGemma.
            raw_text: The original text content of the table (if available) for indentation analysis.
        """
        if not results:
            return []

        # 1. If we have raw text, try to enhance results with indentation info
        annotated_results = self._annotate_indentation(results, raw_text) if raw_text else [{"res": r, "indent": 0} for r in results]

        # 2. Build Hierarchy
        normalized = []
        parent_stack: List[dict] = [] # List of {res: ExtractionResult, indent: int}

        for i, item in enumerate(annotated_results):
            current_res = item["res"]
            current_indent = item["indent"]
            
            # Heuristic: Is this a category?
            is_category_by_type = self._is_category_value(current_res.value)
            is_category_by_name = self._is_category_name(current_res.variable_name)
            
            # Determine Parent
            parent = None
            
            # Logic 1: Indentation (Visual)
            # Find the nearest preceding variable with LESS indentation
            while parent_stack and parent_stack[-1]["indent"] >= current_indent:
                parent_stack.pop()
            
            if parent_stack:
                visual_parent = parent_stack[-1]["res"]
                if is_category_by_type or is_category_by_name:
                    parent = visual_parent

            # Logic 3: Semantic Set / Orphan Categorization (Fallback)
            if not parent and (is_category_by_type or is_category_by_name) and normalized:
                last_var = normalized[-1]
                if not last_var.attributes.get("category"):
                    parent = last_var

            if parent:
                new_res = current_res.model_copy()
                new_res.variable_name = parent.variable_name
                new_res.attributes["category"] = current_res.variable_name
                new_res.attributes["is_derived_child"] = True
                normalized.append(new_res)
            else:
                normalized.append(current_res)
                parent_stack.append(item)

        return normalized

    def _annotate_indentation(self, results: List[ExtractionResult], raw_text: str) -> List[dict]:
        lines = raw_text.splitlines()
        annotated = []
        last_line_idx = -1
        
        for res in results:
            search_range = lines[last_line_idx+1:] 
            target = res.variable_name.lower().strip()
            
            if not target:
                annotated.append({"res": res, "indent": 0})
                continue

            for j, line in enumerate(search_range):
                if target in line.lower():
                    real_idx = last_line_idx + 1 + j
                    indent = len(line) - len(line.lstrip())
                    annotated.append({"res": res, "indent": indent})
                    last_line_idx = real_idx
                    break
            else:
                annotated.append({"res": res, "indent": 0})
                
        return annotated

    def _is_category_value(self, value: any) -> bool:
        val_str = str(value).strip()
        if re.search(r'\d+\s*\(\s*[\d\.]+\%?\s*\)', val_str):
            return True
        if re.search(r'\d+\s*\/\s*\d+', val_str):
            return True
        return False

    def _is_category_name(self, name: str) -> bool:
        name = name.lower().strip()
        common_cats = ["male", "female", "yes", "no", "<", ">", "≤", "≥", "total", "none"]
        if any(c in name for c in common_cats):
            return True
        if re.match(r'^[\d\.\-\–]+$', name):
            return True
        return False
