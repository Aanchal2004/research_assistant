from google import genai

client = genai.Client(api_key="AIzaSyB63ns6Q8pW9NZC9-6n9fKVVDIk-6amZDo")

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Explain how AI works in a few words"
)

print(response.text) 
#print(response.json())
import google.generativeai as genai

genai.configure(api_key="AIzaSyB63ns6Q8pW9NZC9-6n9fKVVDIk-6amZDo")

for model in genai.list_models():
    print(model.name)

data = response.model_dump()

model = data["model_version"]

#text = data["candidates"][0]["content"]["parts"][0]["text"]

#finish = data["candidates"][0]["finish_reason"]

#tokens = data["usage_metadata"]["total_token_count"]

print(model)
'''print(text)
print(finish)
print(tokens)
'''
