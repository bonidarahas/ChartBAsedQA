import os
import torch

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
from dotenv import load_dotenv
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
from huggingface_hub import login

load_dotenv()
login(token=os.getenv("HUGGINGFACE_TOKEN"))

BASE_MODEL = "meta-llama/Llama-3.2-3B-Instruct"
FINETUNED_MODEL = os.path.join(BASE_DIR, "models", "superstore-llama")


def load_model():
    print("Loading fine-tuned model...")
    tokenizer = AutoTokenizer.from_pretrained(FINETUNED_MODEL)
    model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL,
        torch_dtype=torch.float16,
        device_map="auto",
    )
    model = PeftModel.from_pretrained(model, FINETUNED_MODEL)
    model.eval()
    return model, tokenizer


def ask(model, tokenizer, question):
    prompt = (
        f"<|begin_of_text|><|start_header_id|>user<|end_header_id|>\n"
        f"{question}<|eot_id|>"
        f"<|start_header_id|>assistant<|end_header_id|>\n"
    )
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=200,
            temperature=0.1,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id,
        )
    response = tokenizer.decode(
        outputs[0][inputs["input_ids"].shape[1]:],
        skip_special_tokens=True
    )
    return response.strip()


def main():
    model, tokenizer = load_model()
    print("\nSuperstore AI ready! Type 'exit' to quit.\n")

    while True:
        question = input("Your question: ")
        if question.lower() == "exit":
            break
        answer = ask(model, tokenizer, question)
        print(f"\nAnswer: {answer}\n")


if __name__ == "__main__":
    main()
