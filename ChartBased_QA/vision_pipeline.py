import os
import torch
from PIL import Image, ImageFilter, ImageEnhance
from dotenv import load_dotenv
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
from huggingface_hub import login
from data_answerer import answer_from_data
from ocr_answerer import answer_external_chart

load_dotenv()
login(token=os.getenv("HUGGINGFACE_TOKEN"))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VISION_MODEL = "Qwen/Qwen2-VL-7B-Instruct"

# OCR reader — lazily initialised, reused across calls
_ocr_reader = None
# Cache OCR results by image path to avoid reprocessing same image
_ocr_cache = {}


def get_ocr_reader():
    global _ocr_reader
    if _ocr_reader is None:
        try:
            import easyocr
            _ocr_reader = easyocr.Reader(["en"], gpu=torch.cuda.is_available(), verbose=False)
        except ImportError:
            _ocr_reader = None
    return _ocr_reader


def preprocess_for_ocr(image_path):
    """
    Upscale and sharpen the image before OCR.
    Returns path to the enhanced image (saved to a temp file).
    Small text in charts is often too low-res for OCR to read reliably at
    original size — 2x upscaling + sharpening fixes most of this.
    """
    img = Image.open(image_path).convert("RGB")
    w, h = img.size
    img = img.resize((w * 2, h * 2), Image.LANCZOS)
    img = img.filter(ImageFilter.SHARPEN)
    img = img.filter(ImageFilter.SHARPEN)
    img = ImageEnhance.Contrast(img).enhance(1.4)
    enhanced_path = image_path.replace(".png", "_enhanced.png").replace(".jpg", "_enhanced.png").replace(".jpeg", "_enhanced.png")
    img.save(enhanced_path)
    return enhanced_path


def extract_ocr_results(image_path):
    """Run EasyOCR on the enhanced image, cached by original image path."""
    if image_path in _ocr_cache:
        return _ocr_cache[image_path]
    reader = get_ocr_reader()
    if reader is None:
        return []
    try:
        enhanced_path = preprocess_for_ocr(image_path)
        results = reader.readtext(enhanced_path, detail=1, paragraph=False)
        # Scale bounding boxes back to original image coordinates (halve x,y)
        scaled = []
        for bbox, text, conf in results:
            scaled_bbox = [[p[0] / 2, p[1] / 2] for p in bbox]
            scaled.append((scaled_bbox, text, conf))
        results = scaled
    except Exception:
        results = []
    _ocr_cache[image_path] = results
    return results


def load_model():
    print("Loading Qwen2-VL-7B vision model...")
    processor = AutoProcessor.from_pretrained(VISION_MODEL)
    model = Qwen2VLForConditionalGeneration.from_pretrained(
        VISION_MODEL,
        torch_dtype=torch.bfloat16,
        device_map="auto",
    )
    model.eval()
    return model, processor


def answer_with_vision_model(model, processor, image_path, question, ocr_text=""):
    """Use Qwen2-VL to answer a question about a chart image."""
    try:
        from qwen_vl_utils import process_vision_info
    except ImportError:
        return "Please install qwen-vl-utils: pip install qwen-vl-utils"

    ocr_hint = f"\nText visible in this chart (from OCR): {ocr_text}\n" if ocr_text else ""

    messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "image": Image.open(image_path).convert("RGB"),
                },
                {
                    "type": "text",
                    "text": (
                        f"You are a chart analysis expert. Examine this chart carefully.{ocr_hint}"
                        f"\nAnswer this question based only on what is shown in the chart:\n{question}"
                    ),
                },
            ],
        }
    ]

    text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    image_inputs, video_inputs = process_vision_info(messages)
    inputs = processor(
        text=[text],
        images=image_inputs,
        videos=video_inputs,
        padding=True,
        return_tensors="pt",
    ).to(next(model.parameters()).device)

    with torch.no_grad():
        output = model.generate(
            **inputs,
            max_new_tokens=256,
            temperature=0.1,
            do_sample=True,
            repetition_penalty=1.1,
        )

    generated_ids = output[0][inputs["input_ids"].shape[1]:]
    return processor.decode(generated_ids, skip_special_tokens=True).strip()


def answer_question(model, processor, image_path, question, external=False):
    chart_filename = os.path.basename(image_path)

    # Superstore charts: answer directly from data (always accurate)
    if not external:
        direct_answer = answer_from_data(chart_filename, question)
        if direct_answer:
            return direct_answer

    # All charts (external + unrecognised Superstore questions):
    # Step 1 — spatial OCR-based logical answering
    ocr_results = extract_ocr_results(image_path)
    ocr_answer = answer_external_chart(question, ocr_results)
    if ocr_answer:
        return ocr_answer

    # Step 2 — Qwen2-VL vision model fallback
    ocr_text = " | ".join([r[1] for r in ocr_results if len(r) >= 2]) if ocr_results else ""
    return answer_with_vision_model(model, processor, image_path, question, ocr_text)
