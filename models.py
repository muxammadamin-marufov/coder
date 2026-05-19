import google.generativeai as genai

genai.configure(api_key="Your api key")

print("Qo'llab-quvvatlanadigan modellar:")
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(f"Model nomi: {m.name}")
        print(f"Tavsifi: {m.description}")
        print(f"Imkoniyatlari: {m.supported_generation_methods}")
        print("-" * 30)