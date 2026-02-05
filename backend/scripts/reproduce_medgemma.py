import torch
from transformers import AutoProcessor, AutoModelForImageTextToText
from PIL import Image
import sys
import os

# Adjust path to point to where the model is expected to be
MODEL_PATH = "/content/drive/MyDrive/hypoai/models/medgemma-1.5-4b-it"
IMAGE_PATH = "/content/drive/MyDrive/hypoai/temp_batches/assets/testPaper1/figure_p17_53.png"

def test_inference():
    print(f"Checking model path: {MODEL_PATH}")
    if not os.path.exists(MODEL_PATH):
        print("Model path does not exist!")
        return

    print(f"Checking image path: {IMAGE_PATH}")
    if not os.path.exists(IMAGE_PATH):
        print("Image path does not exist!")
        return

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Device: {device}")

    try:
        print("Loading processor...")
        processor = AutoProcessor.from_pretrained(MODEL_PATH)
        print("Loading model...")
        model = AutoModelForImageTextToText.from_pretrained(
            MODEL_PATH,
            torch_dtype=torch.bfloat16 if device == "cuda" else torch.float32,
            device_map=device
        )
        print("Model loaded.")
    except Exception as e:
        print(f"Failed to load model/processor: {e}")
        return

    # --- FIX: Use Chat Template to handle Special Tokens ---
    # Instead of manual string construction, we define a conversation
    conversation = [
        {
            "role": "user",
            "content": [
                {"type": "image"},
                {"type": "text", "text": "Describe this image."}
            ]
        }
    ]
    
    # Render the prompt using the tokenizer's template
    # This automatically inserts the correct <image> token ID and format
    prompt = processor.tokenizer.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)
    print(f"Formatted Prompt: {prompt}") 

    image = Image.open(IMAGE_PATH).convert("RGB")

    print("Processing inputs...")
    try:
        inputs = processor(text=prompt, images=image, return_tensors="pt")
        inputs = {k: v.to(device) for k, v in inputs.items()}
        
        print("Input keys:", inputs.keys())
        if "input_ids" in inputs:
            print("Input IDs shape:", inputs["input_ids"].shape)
        if "pixel_values" in inputs:
            print("Pixel values shape:", inputs["pixel_values"].shape)

        print("Generating...")
        generated_ids = model.generate(**inputs, max_new_tokens=50)
        generated_text = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
        print(f"Output: {generated_text}")
    except Exception as e:
        print(f"Generation failed: {e}")
        # Print tokens to debug if it fails again
        if 'inputs' in locals() and "input_ids" in inputs:
             print("Tokens:", inputs['input_ids'][0])

if __name__ == "__main__":
    test_inference()