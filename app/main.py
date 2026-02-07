
import os, datetime, json, requests

OUTPUT="output"

def call_ollama(topic):
    url=os.getenv("OLLAMA_URL","http://host.docker.internal:11434")+"/api/generate"
    model=os.getenv("OLLAMA_MODEL","llama3")
    prompt=f"Write a 15 minute christian devotional about {topic} with at least 10 bible verses."
    try:
        r=requests.post(url,json={"model":model,"prompt":prompt,"stream":False},timeout=300)
        return r.json().get("response","Devotional failed")
    except:
        return f"Devotional about {topic}. (Ollama offline fallback)"

def fetch_image(topic):
    try:
        return requests.get(f"https://source.unsplash.com/featured/?{topic},worship,jesus").url
    except:
        return ""

def save_devotional(topic,voice,text,image):
    import asyncio, edge_tts
    today=str(datetime.date.today())
    os.makedirs(OUTPUT,exist_ok=True)
    audio=f"{OUTPUT}/{today}.mp3"

    async def gen():
        t=edge_tts.Communicate(text,voice)
        await t.save(audio)
    asyncio.run(gen())

    data={"date":today,"topic":topic,"text":text,"image":image,"audio":audio}
    with open(f"{OUTPUT}/{today}.json","w") as f:
        json.dump(data,f)
    return data

def generate(topic,voice):
    text=call_ollama(topic)
    img=fetch_image(topic)
    return save_devotional(topic,voice,text,img)
