import json
import argparse
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, AutoConfig
from pathlib import Path

def load_model(model_path, retries=2):
    model_path = Path(model_path)
    print(f"Loading model from: {model_path}")

    tokenizer, model = None, None

    for attempt in range(retries):
        try:
            # Load tokenizer
            tokenizer = AutoTokenizer.from_pretrained(model_path, local_files_only=True)

            # Load config
            config = AutoConfig.from_pretrained(model_path, local_files_only=True)

            # Load model in low memory mode
            model_file = model_path / "pytorch_model.bin"
            if not model_file.exists():
                raise RuntimeError(f"❌ {model_file} not found!")

            # Load weights manually with weights_only=False
            state_dict = torch.load(model_file, map_location="cpu", weights_only=False)
            model = AutoModelForCausalLM.from_config(config, low_cpu_mem_usage=True)
            model.load_state_dict(state_dict)

            # Convert model to half precision if GPU is available
            if torch.cuda.is_available():
                model = model.half().cuda()
            
            model.eval()  # disable gradient computation
            print("✅ Model loaded successfully")
            break
        except Exception as e:
            print(f"⚠️ Attempt {attempt+1} failed: {e}")
            if attempt + 1 == retries:
                raise RuntimeError(
                    f"❌ Could not load model from {model_path}. "
                    "Make sure pytorch_model.bin and config.json exist and are correct."
                )

    return tokenizer, model


def generate_fix(tokenizer, model, buggy_code):
    prompt = f"""You are an AI bug-fix assistant. 
Buggy Code:
{buggy_code}

Task: Identify the bug, fix it, and explain your reasoning.
Output format:
Fixed Code:
<your fixed code here>

Explanation:
<your reasoning here>
"""
    inputs = tokenizer(prompt, return_tensors="pt")
    if torch.cuda.is_available():
        inputs = {k: v.cuda() for k, v in inputs.items()}

    with torch.no_grad():  # save memory during inference
        outputs = model.generate(
            **inputs,
            max_new_tokens=256,
            temperature=0.2,
            do_sample=False
        )
    return tokenizer.decode(outputs[0], skip_special_tokens=True)


def main(args):
    tokenizer, model = load_model(args.model)

    with open(args.input, "r", encoding="utf-8") as f:
        data = [json.loads(line) for line in f]

    results = []
    for i, item in enumerate(data, start=1):
        buggy = item.get("buggy", "")
        print(f"\n🔧 Processing sample {i}/{len(data)}...")
        fixed_output = generate_fix(tokenizer, model, buggy)
        results.append({
            "original": buggy,
            "model_output": fixed_output
        })

    with open(args.output, "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"\n✅ Inference complete! Saved results to {args.output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=str, required=True, help="Path to model folder")
    parser.add_argument("--input", type=str, required=True, help="Path to JSONL with buggy code")
    parser.add_argument("--output", type=str, required=True, help="Where to save model outputs")
    args = parser.parse_args()
    main(args)
