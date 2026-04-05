import google.generativeai as genai

genai.configure(api_key="AIzaSyNEW_KEY_HERE")  # ✅ NEW KEY

model = genai.GenerativeModel("gemini-1.5-flash")

response = model.generate_content("Hello")
print(response.text)
