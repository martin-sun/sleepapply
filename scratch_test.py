"""
Scratch test: Verify Kimi Coding API works via Anthropic SDK.

Based on BlunderBook's proven usage pattern:
  anthropic.Anthropic(api_key=..., base_url="https://api.kimi.com/coding/")
"""
import os
import asyncio
from dotenv import load_dotenv
import anthropic

load_dotenv()

def test_kimi_anthropic_sync():
    api_key = os.getenv("KIMI_API_KEY")
    base_url = os.getenv("KIMI_BASE_URL", "https://api.kimi.com/coding/")
    model = os.getenv("KIMI_MODEL", "kimi-k2.6")

    print(f"Testing Kimi via Anthropic SDK")
    print(f"  base_url: {base_url}")
    print(f"  model:    {model}")

    client = anthropic.Anthropic(api_key=api_key, base_url=base_url)

    try:
        response = client.messages.create(
            model=model,
            max_tokens=256,
            messages=[{"role": "user", "content": "Hello, say hi in one sentence."}],
        )
        text = "".join(b.text for b in response.content if b.type == "text")
        print(f"  ✅ Success: {text}")
        return True
    except Exception as e:
        print(f"  ❌ Failed: {e}")
        return False

if __name__ == "__main__":
    test_kimi_anthropic_sync()
