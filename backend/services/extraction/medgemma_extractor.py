import torch
from transformers import AutoProcessor, AutoModelForImageTextToText, BitsAndBytesConfig
from PIL import Image
import json
import re
from typing import List, Optional
from synthai.backend.schemas import ExtractionResult, PICO

MODEL_PATH = "/content/drive/MyDrive/hypoai/models/medgemma-1.5-4b-it"

class MedGemmaExtractor:
    """
    Multimodal variable extraction using MedGemma.
    Robust against 'thinking' tokens and chatty responses.
    """
    
    SEMANTIC_GUIDANCE = (
        "Focus on variables that belong to these clinical categories: "
        "Findings, Diseases, Surgical Procedures (including hardware/implants), "
        "Laboratory Results, Clinical Attributes, Anatomical Structures, and Medical Devices."
    )

    def __init__(self, model_path=MODEL_PATH):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.dtype = torch.bfloat16 if self.device == "cuda" else torch.float32
        
        print(f"Loading MedGemma from {model_path} on {self.device}...")
        
        quantization_config = None
        if self.device == "cuda":
            quantization_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=self.dtype
            )

        try:
            self.processor = AutoProcessor.from_pretrained(model_path)
            self.model = AutoModelForImageTextToText.from_pretrained(
                model_path, 
                torch_dtype=self.dtype,
                quantization_config=quantization_config,
                device_map=self.device
            )
            print("MedGemma loaded successfully.")
        except Exception as e:
            print(f"Error loading MedGemma: {e}")
            raise

    def extract_table_text(self, text_content: str, caption: str, pico: Optional[PICO] = None) -> List[ExtractionResult]:
        try:
            pico_context = self._format_pico(pico)
            
            # Direct, strict prompt with a required start token
            prompt = (
                f"Identify every measured variable in this medical table data.\n"
                f"Research Focus: {pico_context}\n"
                f"{self.SEMANTIC_GUIDANCE}\n"
                f"Context: {caption}\n"
                f"Table Data:\n{text_content}\n\n"
                f"Output the results as a JSON list. Example format:\n"
                f'[{"{"}"variable_name": "Locked lateral plate", "value": "90 (74%)", "unit": "n (%)", "cohort_group": "Commonly"{"}"}]\n'
                f"IMPORTANT: You may think first, but you MUST end your response with the JSON block wrapped in ```json ... ``` tags."
            )

            conversation = [{"role": "user", "content": [{"type": "text", "text": prompt}]}]
            return self._run_inference(conversation)
        except Exception as e:
            print(f"Text Extraction failed: {e}")
            return []

    def extract(self, image_path: str, caption: str, pico: Optional[PICO] = None) -> List[ExtractionResult]:
        try:
            image = Image.open(image_path).convert("RGB")
            pico_context = self._format_pico(pico)
            
            instruction = (
                f"Analyze this image. Extract all clinical variables and values.\n"
                f"Focus: {pico_context}\n"
                f"Output ONLY a JSON list wrapped in ```json ... ``` tags."
            )

            conversation = [
                {"role": "user", "content": [{"type": "image", "image": image}, {"type": "text", "text": instruction}]}
            ]
            return self._run_inference(conversation)
        except Exception as e:
            print(f"Visual Extraction failed: {e}")
            return []

    def _format_pico(self, pico: Optional[PICO]) -> str:
        if not pico: return "All clinical variables."
        return f"P: {pico.population}, I: {pico.intervention}, C: {pico.comparison}, O: {pico.outcome}"

    def _run_inference(self, conversation) -> List[ExtractionResult]:
        inputs = self.processor.apply_chat_template(
            conversation,
            add_generation_prompt=True,
            tokenize=True,
            return_dict=True,
            return_tensors="pt"
        )
        inputs = {k: v.to(self.model.device) for k, v in inputs.items()}
        
        with torch.inference_mode():
            # Stop early if the model is repeating itself, but allow for long output
            generated_ids = self.model.generate(
                **inputs, 
                max_new_tokens=2048, 
                do_sample=False,
                pad_token_id=self.processor.tokenizer.pad_token_id
            )
            
        input_len = inputs['input_ids'].shape[-1]
        generated_text = self.processor.batch_decode(generated_ids[:, input_len:], skip_special_tokens=True)[0]
        
        print(f"    [MedGemma] Raw Result length: {len(generated_text)}")
        return self._parse_json(generated_text)

    def _parse_json(self, text: str) -> List[ExtractionResult]:
        """
        Hyper-aggressive JSON extraction.
        Finds JSON content even if buried deep under 'thoughts'.
        """
        results = []
        
        # 1. Look for ```json ... ``` blocks (highest priority)
        json_blocks = re.findall(r'```json\s*(.*?)```', text, re.DOTALL)
        
        # 2. If no blocks, find anything between the first [ and the last ]
        if not json_blocks:
            start = text.find('[')
            end = text.rfind(']')
            if start != -1 and end != -1:
                json_blocks = [text[start:end+1]]
        
        # 3. If still nothing, find anything between the first { and last }
        if not json_blocks:
            start = text.find('{')
            end = text.rfind('}')
            if start != -1 and end != -1:
                json_blocks = [text[start:end+1]]

        for block in json_blocks:
            try:
                # Clean common hallucinations
                clean_block = block.strip()
                # Remove trailing commas before closing brackets
                clean_block = re.sub(r',\s*\]', ']', clean_block)
                clean_block = re.sub(r',\s*\}', '}', clean_block)
                
                data = json.loads(clean_block)
                if isinstance(data, dict): data = [data]
                
                for item in data:
                    results.append(ExtractionResult(
                        variable_name=str(item.get("variable_name", "Unknown")),
                        value=item.get("value", ""),
                        unit=item.get("unit"),
                        cohort_group=item.get("cohort_group"),
                        p_value=self._parse_float(item.get("p_value")),
                        attributes=item.get("attributes", {}),
                        relationships=item.get("relationships", [])
                    ))
            except Exception as e:
                print(f"    [MedGemma] Block Parse Error: {e}")
                
        return results

    def _parse_float(self, val):
        if val is None: return None
        try: return float(str(val).replace("<", "").replace(">", "").strip())
        except: return None