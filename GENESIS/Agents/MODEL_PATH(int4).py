from transformers import AutoTokenizer, AutoModelForCausalLM, TextStreamer
import torch
# --- Model ---
print("Loading model... forcing CPU bypass for the 2013 soul.")
try:
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_PATH,
        device_map={"": "cpu"}, # Force every layer to the heart of the potato
        trust_remote_code=True,
        torch_dtype=torch.float32, # Don't let it try to use float16/half-precision (usually a GPU thing)
        low_cpu_mem_usage=True
    )
except Exception as e:
    print(f"\nERROR: The potato is resisting: {e}")
    # If this fails, it's because AutoRound kernels are hard-coded for GPU.
    # Exit here for now. The user needs to fix deps first.
    import sys
    sys.exit(1)

# --- Generation ---
# The generation part of your code is fine.
print("Generating response...")
prompt = "Give me a short introduction to large language models."
inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
streamer = TextStreamer(tokenizer)
output_ids = model.generate(
    **inputs,
    max_new_tokens=256,
    do_sample=False,
    streamer=streamer # See the "meat" as it's carved
)

with torch.no_grad():
    output_ids = model.generate(
        **inputs,
        max_new_tokens=256,
        do_sample=False
    )

output_text = tokenizer.decode(output_ids[0], skip_special_tokens=True)
print("\n--- Response ---")
print(output_text)

low_cpu_mem_usage=True,
        offload_folder="offload", # Create a folder named 'offload'
        offload_state_dict=True
