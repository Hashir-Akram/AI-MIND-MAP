# backend/llm_handler.py

import httpx
import json

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "gemma"

def ask_llm(prompt: str) -> str:
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": True
    }

    full_response = ""

    try:
        with httpx.stream("POST", OLLAMA_URL, json=payload, timeout=60.0) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if line:
                    try:
                        data = json.loads(line)
                        token = data.get("response", "")
                        full_response += token
                    except json.JSONDecodeError:
                        continue
        return full_response.strip()

    except Exception as e:
        print(f"[Ollama Error] {e}")
        return "⚠️ Could not get a response from Gemma."


def generate_mind_map(topic: str) -> dict:
    prompt = f"""
Create a professional business-style mind map for the topic "{topic}".
Structure the response in valid JSON format like this:

{{
  "topic": "{topic}",
  "subtopics": [
    {{
      "name": "Subtopic 1",
      "children": [
        {{
          "name": "Child 1",
          "explanation": "Brief explanation of what Child 1 means or includes."
        }},
        {{
          "name": "Child 2",
          "explanation": "Explanation of Child 2 in a simple business context."
        }}
      ]
    }},
    {{
      "name": "Subtopic 2",
      "children": [
        {{
          "name": "Child A",
          "explanation": "Explanation of Child A."
        }}
      ]
    }}
  ]
}}

Please **only** output clean, valid JSON — no extra text or markdown.
Keep explanations short, 1-2 lines, in clear professional language.
"""


    output = ask_llm(prompt)

    try:
        # Safely extract and parse JSON
        json_start = output.find('{')
        json_end = output.rfind('}') + 1
        json_str = output[json_start:json_end]

        return json.loads(json_str)

    except Exception as e:
        return {
            "error": "Could not parse AI response.",
            "raw_output": output,
            "details": str(e)
        }
