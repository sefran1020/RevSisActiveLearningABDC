#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test with a simplified version of the prompt to isolate the issue
"""

import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

def test_simplified_prompts():
    """Test with progressively more complex prompts to find the breaking point."""

    api_key = os.getenv('OPENROUTER_API_KEY')
    if not api_key:
        print("[ERROR] OPENROUTER_API_KEY not found")
        return

    api_url = 'https://openrouter.ai/api/v1/chat/completions'
    model = 'qwen/qwen-2.5-72b-instruct'

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/screening-tool",
        "X-Title": "Criteria Generator Test"
    }

    # Test 1: Simple JSON generation
    print("[TEST 1] Simple JSON generation...")
    simple_json_prompt = """Generate a simple JSON object with the following structure:
{
  "name": "Test Project",
  "criteria": ["criterion1", "criterion2"]
}

Provide ONLY the JSON, no other text."""

    payload1 = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a helpful assistant that generates JSON."},
            {"role": "user", "content": simple_json_prompt}
        ],
        "temperature": 0.7,
        "max_tokens": 500,
    }

    try:
        response = requests.post(api_url, headers=headers, json=payload1, timeout=30)
        result = response.json()
        content = result['choices'][0]['message']['content']
        print(f"  [OK] Content length: {len(content)} chars")
        print(f"  [OK] Preview: {content[:100]}")
    except Exception as e:
        print(f"  [ERROR] Failed: {e}")

    # Test 2: Request with embedded JSON in prompt
    print("\n[TEST 2] Prompt with embedded JSON template...")
    embedded_json_prompt = """You are an expert. Generate criteria following this template:

```json
{
  "searchString": {
    "description": "Base search string",
    "query": "TO BE FILLED"
  },
  "screeningPhases": {
    "phase_1": {
      "inclusion_criteria": {
        "must_contain": ["keyword1", "keyword2"]
      }
    }
  }
}
```

Generate the criteria now."""

    payload2 = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are an expert in systematic review methodology."},
            {"role": "user", "content": embedded_json_prompt}
        ],
        "temperature": 0.7,
        "max_tokens": 1000,
    }

    try:
        response = requests.post(api_url, headers=headers, json=payload2, timeout=30)
        result = response.json()
        content = result['choices'][0]['message']['content']
        finish_reason = result['choices'][0].get('finish_reason')
        print(f"  [OK] Content length: {len(content)} chars")
        print(f"  [OK] Finish reason: {finish_reason}")
        if len(content) < 100:
            print(f"  [WARN] Content: {content}")
    except Exception as e:
        print(f"  [ERROR] Failed: {e}")

    # Test 3: With the actual complex template from the original prompt
    print("\n[TEST 3] Full template like original (but shorter)...")

    # Load actual prompt to extract the template portion
    try:
        with open('last_generated_prompt.txt', 'r', encoding='utf-8') as f:
            actual_prompt = f.read()

        # Extract just the output format section
        start_marker = "# OUTPUT FORMAT"
        if start_marker in actual_prompt:
            output_section = actual_prompt[actual_prompt.index(start_marker):]
            # Take first 5000 chars of the template
            template_prompt = f"""Generate criteria for a systematic review.

{output_section[:5000]}

Generate the complete JSON now."""

            payload3 = {
                "model": model,
                "messages": [
                    {"role": "system", "content": "You are an expert in systematic review methodology."},
                    {"role": "user", "content": template_prompt}
                ],
                "temperature": 0.7,
                "max_tokens": 10000,
            }

            response = requests.post(api_url, headers=headers, json=payload3, timeout=120)
            result = response.json()
            content = result['choices'][0]['message']['content']
            finish_reason = result['choices'][0].get('finish_reason')
            output_tokens = result.get('usage', {}).get('completion_tokens', 0)

            print(f"  Status: {response.status_code}")
            print(f"  Content length: {len(content)} chars")
            print(f"  Finish reason: {finish_reason}")
            print(f"  Output tokens: {output_tokens}")

            if len(content) == 0:
                print(f"  [ERROR] EMPTY RESPONSE - This is the problem!")
                print(f"  Full choice: {json.dumps(result['choices'][0], indent=2)}")
            else:
                print(f"  [OK] Got response: {content[:200]}...")

    except FileNotFoundError:
        print("  [WARN] last_generated_prompt.txt not found, skipping")
    except Exception as e:
        print(f"  [ERROR] Failed: {type(e).__name__}: {e}")

    # Test 4: Try a different model
    print("\n[TEST 4] Try with a different model (DeepSeek R1)...")
    payload4 = {
        "model": "deepseek/deepseek-r1",
        "messages": [
            {"role": "system", "content": "You are an expert in systematic review methodology."},
            {"role": "user", "content": "Generate a simple JSON object with inclusion criteria for a systematic review. Keep it very brief."}
        ],
        "temperature": 0.7,
        "max_tokens": 1000,
    }

    try:
        response = requests.post(api_url, headers=headers, json=payload4, timeout=30)
        result = response.json()
        content = result['choices'][0]['message']['content']
        print(f"  [OK] DeepSeek R1 response length: {len(content)} chars")
        print(f"  [OK] Preview: {content[:100]}")
    except Exception as e:
        print(f"  [WARN] DeepSeek failed (might not have access): {e}")

if __name__ == "__main__":
    print("="*70)
    print("Progressive Prompt Testing")
    print("="*70)
    test_simplified_prompts()
    print("\n" + "="*70)
