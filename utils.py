import ffmpeg
from json import load, dumps
from os import remove
from youtube_transcript_api import YouTubeTranscriptApi
from time import sleep

def compressVideo(input, output):
    sleep(2)
    (
        ffmpeg
        .input(input)
        .output(output, vcodec="libvpx-vp9", acodec="libopus", crf=30)
        .run()
    )
    
    remove(input)

def aiSummary(client, url, questions, task):
    ytt_api = YouTubeTranscriptApi()
    fetched_transcript = ytt_api.fetch(url.split("v=")[1], languages=['en'])
    transcript = "\n".join([snippet['text'] for snippet in fetched_transcript.to_raw_data()])
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": f"Create a summary of this video {url}, also include your answers to these questions: {questions} Here is the transcript: {transcript}"}]
    )
    
    task["AISummary"] = response.choices[0].message.content
    
    with open("task.json", "w") as f:
        f.write(dumps(task, indent=4))