#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Debug script to test OpenRouter API call and diagnose empty response issue
"""

import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

def test_api_call():
    """Test a simple API call to diagnose the issue."""

    # Check API key
    api_key = os.getenv('OPENROUTER_API_KEY')
    if not api_key:
        print("[ERROR] OPENROUTER_API_KEY not found in environment or .env file")
        print("[INFO] Please create a .env file with: OPENROUTER_API_KEY=your_key_here")
        return

    print(f"[OK] API key found: {api_key[:10]}...{api_key[-4:]}")

    # Test with a simple prompt first
    api_url = 'https://openrouter.ai/api/v1/chat/completions'
    model = 'qwen/qwen-2.5-72b-instruct'

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/screening-tool",
        "X-Title": "Criteria Generator Debug"
    }

    # Simple test payload
    simple_payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "You are a helpful assistant."
            },
            {
                "role": "user",
                "content": "Say 'Hello, World!' and nothing else."
            }
        ],
        "temperature": 0.7,
        "max_tokens": 100,
    }

    print("\n[TEST 1] Testing with simple prompt...")
    try:
        response = requests.post(api_url, headers=headers, json=simple_payload, timeout=30)
        print(f"  Status code: {response.status_code}")

        if response.status_code != 200:
            print(f"  Error response: {response.text}")
            return

        result = response.json()
        print(f"  Full response keys: {result.keys()}")

        # Check response structure
        if 'choices' in result and len(result['choices']) > 0:
            content = result['choices'][0].get('message', {}).get('content', '')
            print(f"  Content: '{content}'")
            print(f"  Content length: {len(content)} characters")
        else:
            print(f"  [ERROR] Unexpected response structure: {json.dumps(result, indent=2)}")

        # Check for usage info
        if 'usage' in result:
            print(f"  Token usage: {result['usage']}")

    except Exception as e:
        print(f"  [ERROR] {type(e).__name__}: {str(e)}")
        return

    # Now test with the actual prompt from last_generated_prompt.txt
    print("\n[TEST 2] Testing with actual generated prompt...")

    try:
        with open('last_generated_prompt.txt', 'r', encoding='utf-8') as f:
            actual_prompt = f.read()

        print(f"  Prompt length: {len(actual_prompt)} characters")

        # Estimate tokens (rough approximation: 1 token ≈ 4 characters)
        estimated_tokens = len(actual_prompt) // 4
        print(f"  Estimated input tokens: ~{estimated_tokens}")

        if estimated_tokens > 30000:  # Most models have limits around 32k-128k
            print(f"  [WARN] Prompt might be too large for the model's context window")

        # Try with actual prompt
        actual_payload = {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are an expert in systematic review methodology, specializing in designing clear and precise inclusion/exclusion criteria."
                },
                {
                    "role": "user",
                    "content": actual_prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 10000,
        }

        print("  Calling API with actual prompt...")
        response = requests.post(api_url, headers=headers, json=actual_payload, timeout=120)
        print(f"  Status code: {response.status_code}")

        if response.status_code != 200:
            print(f"  Error response: {response.text[:500]}")

            # Save full error response
            with open('api_error_response.txt', 'w', encoding='utf-8') as f:
                f.write(response.text)
            print("  [INFO] Full error saved to 'api_error_response.txt'")
            return

        result = response.json()

        # Check if there's an error in the response
        if 'error' in result:
            print(f"  [ERROR] API returned error: {result['error']}")
            return

        # Check response structure
        if 'choices' in result and len(result['choices']) > 0:
            choice = result['choices'][0]
            content = choice.get('message', {}).get('content', '')
            finish_reason = choice.get('finish_reason', 'unknown')

            print(f"  Finish reason: {finish_reason}")
            print(f"  Content length: {len(content)} characters")

            if len(content) == 0:
                print(f"  [ERROR] Content is empty!")
                print(f"  Full choice object: {json.dumps(choice, indent=2)}")
            else:
                print(f"  Content preview: {content[:200]}...")

                # Save to file
                with open('debug_llm_response.txt', 'w', encoding='utf-8') as f:
                    f.write(content)
                print("  [INFO] Full response saved to 'debug_llm_response.txt'")
        else:
            print(f"  [ERROR] Unexpected response structure")
            print(f"  Full response: {json.dumps(result, indent=2)[:500]}")

        # Check usage
        if 'usage' in result:
            usage = result['usage']
            print(f"  Token usage:")
            print(f"    Input tokens: {usage.get('prompt_tokens', 'N/A')}")
            print(f"    Output tokens: {usage.get('completion_tokens', 'N/A')}")
            print(f"    Total tokens: {usage.get('total_tokens', 'N/A')}")

    except FileNotFoundError:
        print("  [ERROR] last_generated_prompt.txt not found")
    except Exception as e:
        print(f"  [ERROR] {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("="*70)
    print("OpenRouter API Debug Tool")
    print("="*70)
    test_api_call()
    print("\n" + "="*70)
