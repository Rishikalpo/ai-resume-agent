import os
import asyncio
from openai import OpenAI
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

async def enhance_text(text: str) -> str:
    # Simple synchronous wrapper around OpenAI chat completion - production: add retries, safety filtering
    prompt = f"""Improve this resume text for ATS and professional tone. Return only the improved text (no extra commentary).

ORIGINAL:
{text}
"""
    resp = client.chat.completions.create(
        model='gpt-4o-mini',
        messages=[{'role':'user','content': prompt}],
        max_tokens=800
    )
    # The python-openai client may return a sync object; adapt accordingly
    try:
        return resp.choices[0].message.content
    except Exception:
        # fallback
        return str(resp)

async def stream_enhance_generator(text: str):
    # Demo generator for live preview; in production, use OpenAI streaming or chunked responses.
    words = text.split()
    chunk = []
    for i, w in enumerate(words, 1):
        chunk.append(w)
        if i % 8 == 0:
            await asyncio.sleep(0.02)
            yield ' '.join(chunk)
            chunk = []
    if chunk:
        yield ' '.join(chunk)
