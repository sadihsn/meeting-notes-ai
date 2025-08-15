from fastapi import FastAPI, UploadFile, File, HTTPException
import whisper
import requests
import tempfile
import os
import asyncio

app = FastAPI()

model = whisper.load_model("base")

def call_ollama(prompt: str) -> str:
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": "llama2", "prompt": prompt, "stream": False},
            timeout=60
        )
        response.raise_for_status()
        return response.json()["response"].strip()
    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Ollama API call failed: {e}")

@app.post("/process/")
async def process_audio(file: UploadFile = File(...)):
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        # Run whisper in a non-blocking thread
        transcript = await asyncio.to_thread(lambda: model.transcribe(tmp_path)["text"])

        summary_prompt = f"Summarize the following meeting transcript:\n\n{transcript}"
        tasks_prompt = f"List the key action items from this meeting:\n\n{transcript}"

        summary = call_ollama(summary_prompt)
        action_items = call_ollama(tasks_prompt)

        return {
            "transcript": transcript.strip(),
            "summary": summary,
            "action_items": action_items
        }
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)