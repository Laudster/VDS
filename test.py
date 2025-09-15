from werkzeug.security import generate_password_hash
from youtube_transcript_api import YouTubeTranscriptApi

#print(generate_password_hash("webe=4lp2uGi"))
from openai import OpenAI

client = OpenAI(api_key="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")

url = "https://www.youtube.com/watch?v=aWpUf7PBWto"
questions = "What similarities do you see in the causes of the collapse of the four empires? How did economic and trade challenges affect the stability of the empires? Can you find parallels between these historical collapses and modern states or economies?"

ytt_api = YouTubeTranscriptApi()

fetched_transcript = ytt_api.fetch(url.split("v=")[1], languages=['en'])
transcript = "\n".join([snippet['text'] for snippet in fetched_transcript.to_raw_data()])


response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": f"Create a summary of this video {url}, also include your answers to these questions: {questions} Here is the transcript: {transcript}"}]
)

print(response.choices[0].message.content)