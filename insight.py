import json
import os
from pathlib import Path

def load_utterances():
    """Load utterances_clean.json"""
    path = Path(__file__).parent / "utterances_clean.json"
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)

def format_for_llm(utterances):
    """Format utterances into readable transcript for LLM"""
    lines = []
    for u in utterances:
        speaker = u["speaker"]
        time_str = f"[{u['start_ms']}ms]"
        lines.append(f"{time_str} {speaker}: {u['text']}")
    return "\n".join(lines)

def build_prompt(transcript_text):
    """Build OpenAI API prompt"""
    prompt = f"""You are analyzing a service call recording between a field technician and a customer. 

Below is the transcript with timestamps and speaker labels (A = Technician, B = Customer):

{transcript_text}

---

Perform a comprehensive analysis and return a JSON object with the following structure:

{{
    "meta": {{
      "callType": "string - type of service call (repair/maintenance/installation/consultation)",
      "summary": "string - 2-3 sentence overall summary",
      "overallAssessment": "string - brief overall performance rating",
      "participants": {{ "A": "Technician", "B": "Customer" }},
      "tools": ["AssemblyAI"]
    }},
    "stages": [
      {{
        "id": "introduction",
        "title": "Introduction",
        "coverage": "Good/Partial/Missed - did the technician properly greet and introduce themselves/company?",
        "evidence": [
          {{ "start_ms": 0, "end_ms": 0, "quote": "exact quote from transcript" }}
        ],
        "analysis": ["bullet point observations"],
        "recommendations": ["bullet point suggestions"]
      }},
      {{
        "id": "diagnosis",
        "title": "Problem Diagnosis",
        "coverage": "Good/Partial/Missed - how did tech inquire about and understand the issue?",
        "evidence": [ /* quotes */ ],
        "analysis": [ /* observations */ ],
        "recommendations": [ /* suggestions */ ]
      }},
      {{
        "id": "solution",
        "title": "Solution Explanation",
        "coverage": "Good/Partial/Missed - did tech clearly explain the solution/service?",
        "evidence": [ /* quotes */ ],
        "analysis": [ /* observations */ ],
        "recommendations": [ /* suggestions */ ]
      }},
      {{
        "id": "upsell",
        "title": "Upsell Attempts",
        "coverage": "Good/Partial/Missed - did tech attempt to upsell services/products?",
        "evidence": [ /* quotes */ ],
        "analysis": [ /* observations */ ],
        "recommendations": [ /* suggestions */ ]
      }},
      {{
        "id": "maintenance",
        "title": "Maintenance Plan Offer",
        "coverage": "Good/Partial/Missed - did tech offer maintenance plans or service agreements?",
        "evidence": [ /* quotes */ ],
        "analysis": [ /* observations */ ],
        "recommendations": [ /* suggestions */ ]
      }},
      {{
        "id": "closing",
        "title": "Closing & Thank You",
        "coverage": "Good/Partial/Missed - did tech conclude courteously and thank the customer?",
        "evidence": [ /* quotes */ ],
        "analysis": [ /* observations */ ],
        "recommendations": [ /* suggestions */ ]
      }}
    ],
    "salesInsights": {{
      "signals": ["customer interest signals or buying cues"],
      "positives": ["what went well in sales approach"],
      "missedOpportunities": ["missed upsell cues or gaps"]
    }}
}}

Return ONLY the JSON object, no additional text."""
    
    return prompt

def build_openai_request(prompt):
    """Build OpenAI API request body"""
    return {
        "model": "gpt-4o",  # or gpt-4o-mini, gpt-3.5-turbo
        "messages": [
            {
                "role": "system",
                "content": "You are a service call quality analyst. Analyze transcripts and return structured JSON assessments."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.3,
        "response_format": {"type": "json_object"}
    }

def call_openai(request_body):
    """Call OpenAI API and return parsed JSON."""
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError("Missing dependency: openai. Install with 'pip install openai'.") from exc

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        # Try loading from .env file
        env_path = Path(__file__).parent / ".env"
        if env_path.exists():
            with open(env_path, "r") as f:
                for line in f:
                    line = line.strip()
                    if line.startswith("OPENAI_API_KEY="):
                        api_key = line.split("=", 1)[1]
                        break
        
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY not found. Set it in .env or environment.")

    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(**request_body)
    content = response.choices[0].message.content
    return json.loads(content)

def main():
    utterances = load_utterances()
    transcript_text = format_for_llm(utterances)
    prompt = build_prompt(transcript_text)
    request_body = build_openai_request(prompt)
    
    # Save request for review/manual call
    output_path = Path(__file__).parent / "openai_request.json"
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(request_body, f, indent=2, ensure_ascii=False)
    
    print(f"✓ Generated OpenAI API request: {output_path.name}")
    print(f"✓ Transcript length: {len(transcript_text)} chars")

    auto = os.getenv("OPENAI_AUTO", "1") == "1"
    if auto:
      try:
        result = call_openai(request_body)
        result_path = Path(__file__).parent / "example.json"
        with result_path.open("w", encoding="utf-8") as f:
          json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"✓ Saved analysis to {result_path.name}")
      except Exception as err:
        print(f"! Auto-call failed: {err}")
        print("  Set OPENAI_API_KEY and ensure 'openai' is installed.")
        print("  Or set OPENAI_AUTO=0 to disable auto-call.")
    else:
      print("Auto-call disabled. Set OPENAI_AUTO=1 to enable.")

if __name__ == "__main__":
    main()

