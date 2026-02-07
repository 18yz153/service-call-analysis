# Install the requests package by executing the command "pip install requests"

import requests
import time
import json
import os
from pathlib import Path

# Load API key from environment
api_key = os.getenv("ASSEMBLYAI_API_KEY")
if not api_key:
    # Try loading from .env file
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        with open(env_path, "r") as f:
            for line in f:
                line = line.strip()
                if line.startswith("ASSEMBLYAI_API_KEY="):
                    api_key = line.split("=", 1)[1]
                    break
    
    if not api_key:
        raise RuntimeError("ASSEMBLYAI_API_KEY not found. Set it in .env or environment.")

base_url = "https://api.assemblyai.com"

headers = {
    "authorization": api_key
}
# You can upload a local file using the following code
with open("./39472_N_Darner_Dr_2.m4a", "rb") as f:
  response = requests.post(base_url + "/v2/upload",
                          headers=headers,
                          data=f)

audio_url = response.json()["upload_url"]



data = {
    "audio_url": audio_url,
    "language_detection": True,
    # Uses universal-3-pro for en, es, de, fr, it, pt. Else uses universal-2 for support across all other languages
    "speech_models": ["universal-3-pro", "universal-2"],
    "speaker_labels": True,
    "speakers_expected": 2  # Technician and customer
}

url = base_url + "/v2/transcript"
response = requests.post(url, json=data, headers=headers)

transcript_id = response.json()['id']
polling_endpoint = base_url + "/v2/transcript/" + transcript_id

while True:
  transcription_result = requests.get(polling_endpoint, headers=headers).json()

  if transcription_result['status'] == 'completed':
    # Save full JSON with all metadata
    with open("transcript_full.json", "w", encoding="utf-8") as f:
      json.dump(transcription_result, f, indent=2, ensure_ascii=False)
    
    # Save plain text for easy reading
    transcript_text = transcription_result['text']
    with open("transcript.txt", "w", encoding="utf-8") as f:
      f.write(transcript_text)
    
    # Extract clean utterances
    utterances = transcription_result.get("utterances", [])
    utterances_clean = []
    for u in utterances:
        utterances_clean.append({
            "speaker": u.get("speaker"),
            "start_ms": u.get("start"),
            "end_ms": u.get("end"),
            "text": (u.get("text") or "").strip(),
        })
    
    with open("utterances_clean.json", "w", encoding="utf-8") as f:
        json.dump(utterances_clean, f, ensure_ascii=False, indent=2)
    
    # Chunk for LLM
    chunks = []
    current = []
    current_len = 0
    max_chars = 3500
    
    for u in utterances_clean:
        line = f"[{u['start_ms']}-{u['end_ms']}] {u['speaker']}: {u['text']}"
        if current_len + len(line) + 1 > max_chars and current:
            chunks.append({"chunk": len(chunks) + 1, "content": "\n".join(current)})
            current = []
            current_len = 0
        current.append(line)
        current_len += len(line) + 1
    
    if current:
        chunks.append({"chunk": len(chunks) + 1, "content": "\n".join(current)})
    
    with open("llm_chunks.json", "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)
    
    print(f"✓ Transcription completed!")
    print(f"✓ Saved transcript_full.json (with timestamps)")
    print(f"✓ Saved utterances_clean.json ({len(utterances_clean)} utterances)")
    print(f"✓ Saved llm_chunks.json ({len(chunks)} chunks)")
    print(f"\nTranscript preview:\n{transcript_text[:500]}...")
    break

  elif transcription_result['status'] == 'error':
    raise RuntimeError(f"Transcription failed: {transcription_result['error']}")

  else:
    print(f"Status: {transcription_result['status']}... waiting")
    time.sleep(3)