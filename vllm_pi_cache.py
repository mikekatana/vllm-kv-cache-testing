import requests
import time
import threading
import uuid

# Configuration
API_URL = "http://localhost:8000/v1/completions"
MODEL = "Qwen/Qwen2.5-1.5B-Instruct"

# Your "Safe" Multiplier (fits in 4096 context window)
# 40 * ~60 chars = ~2400 chars + overhead approx 2500 tokens.
SAFE_MULTIPLIER = 150 

def generate_unique_long_prompt():
    unique_id = str(uuid.uuid4())
    # We create a unique base string so vLLM cannot deduplicate/share the cache.
    # Every request looks like "fresh" data to the system.
    #base_text = f"Session ID {unique_id}. Analyzing distributed storage patterns. "
    base_text = f"Session. Analyzing distributed storage patterns. "
    # Repeat to reach approx 2,500 tokens
    return base_text * SAFE_MULTIPLIER

def send_request(thread_id):
    prompt = generate_unique_long_prompt()
    
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "max_tokens": 500,  # We only care about filling the Input Cache
        "temperature": 0.7
    }

    print(f"[Thread-{thread_id}] Sending ~9,000 unique tokens...")
    start = time.time()
    
    try:
        response = requests.post(API_URL, json=payload)
        response.raise_for_status()
        duration = time.time() - start
        print(f"[Thread-{thread_id}] Done in {duration:.2f}s")
    except Exception as e:
        print(f"[Thread-{thread_id}] Error: {e}")

def run_stress_test():
    print("--- Starting Concurrent Cache Saturation Test  ---")
    print("Capacity: ~9,000 tokens (3GB)")
    print("Load:     ~90,000 tokens (10 requests x 9,000)")
    print("Result:   The system MUST evict data to survive.\n")
    
    threads = []
    
    # Launch 5 threads at once
    for i in range(10):
        t = threading.Thread(target=send_request, args=(i,))
        threads.append(t)
        t.start()
        # Very short sleep to ensure they overlap significantly
        time.sleep(0.2)

    for t in threads:
        t.join()

if __name__ == "__main__":
    run_stress_test()
