import os
import json
import torch
from PIL import Image
from dotenv import load_dotenv
from datasets import Dataset
from transformers import (
    LlavaForConditionalGeneration,
    AutoProcessor,
    BitsAndBytesConfig,
)
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from trl import SFTTrainer, SFTConfig
from huggingface_hub import login

load_dotenv()
login(token=os.getenv("HUGGINGFACE_TOKEN"))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_NAME = "llava-hf/llava-1.5-7b-hf"
OUTPUT_DIR = os.path.join(BASE_DIR, "models", "chartqa-llava")
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


def format_prompt(question, answer):
    return (
        f"USER: <image>\n{question}\nASSISTANT: {answer}"
    )


def load_dataset():
    with open(os.path.join(BASE_DIR, "training_data.json"), "r") as f:
        data = json.load(f)

    images, texts = [], []
    for item in data:
        try:
            img = Image.open(item["image"]).convert("RGB")
            text = format_prompt(item["question"], item["answer"])
            images.append(img)
            texts.append(text)
        except Exception as e:
            print(f"Skipping {item['image']}: {e}")

    return Dataset.from_dict({"image": images, "text": texts})


def main():
    print(f"Using device: {DEVICE}")
    if DEVICE == "cuda":
        print(f"GPU: {torch.cuda.get_device_name(0)}")

    dataset = load_dataset()
    print(f"Training on {len(dataset)} VQA examples")

    # 4-bit quantization
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16,
        bnb_4bit_use_double_quant=True,
    )

    print("Loading LLaVA model...")
    model = LlavaForConditionalGeneration.from_pretrained(
        MODEL_NAME,
        quantization_config=bnb_config,
        device_map="auto",
        torch_dtype=torch.bfloat16,
    )
    processor = AutoProcessor.from_pretrained(MODEL_NAME)
    processor.tokenizer.pad_token = processor.tokenizer.eos_token

    # Prepare for QLoRA
    model = prepare_model_for_kbit_training(model)

    lora_config = LoraConfig(
        r=16,
        lora_alpha=32,
        target_modules=["q_proj", "v_proj", "k_proj", "o_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    def collate_fn(examples):
        texts = [e["text"] for e in examples]
        images = [e["image"] for e in examples]
        batch = processor(
            text=texts,
            images=images,
            return_tensors="pt",
            padding=True,
            truncation=False,
        )
        batch["labels"] = batch["input_ids"].clone()
        return batch

    training_args = SFTConfig(
        output_dir=OUTPUT_DIR,
        num_train_epochs=3,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=4,
        learning_rate=2e-4,
        bf16=True,
        logging_steps=5,
        save_steps=50,
        warmup_steps=5,
        lr_scheduler_type="cosine",
        report_to="none",
        dataset_text_field="text",
        remove_unused_columns=False,
    )

    trainer = SFTTrainer(
        model=model,
        train_dataset=dataset,
        args=training_args,
        data_collator=collate_fn,
    )

    print("Starting training...")
    trainer.train()

    trainer.save_model(OUTPUT_DIR)
    processor.save_pretrained(OUTPUT_DIR)
    print(f"Model saved to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
