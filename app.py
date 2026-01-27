import streamlit as st
from google import genai
from dotenv import load_dotenv
import os

# ------------------ ENV ------------------
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

if not API_KEY:
    st.error("GEMINI_API_KEY not found in .env or Streamlit secrets")
    st.stop()

client = genai.Client(api_key=API_KEY)

# ------------------ UI ------------------
st.set_page_config(page_title="Ethical Value Analyzer", layout="centered")
st.title("📖 Islamic Ethical Value Analyzer")

INPUTTEXT = st.text_area(
    "Enter Qur’anic verse / Hadith / Historical narrative",
    height=220
)

# ------------------ ACTION ------------------
if st.button("Analyze"):
    if not INPUTTEXT.strip():
        st.warning("Please enter text to analyze.")
    else:
        with st.spinner("Analyzing..."):
            response = client.models.generate_content(
                model="gemini-3-flash-preview",
                contents=f"""You are an expert in classical Arabic and Islamic ethical analysis.
 
Analyze the following text, which may be a Qur’anic verse, Hadith, or historical narrative.
 
Your task:
1. Identify the SINGLE dominant ethical VALUE that best represents what the entire text is about.
   - Choose one concise Arabic keyword only.
   - This value must represent the main moral theme, not all traits mentioned.
2. Identify the SUB-VALUES:
   - Specific moral qualities that are **directly supported by the text**.
   - At most **4 sub-values**, written in Arabic.
   - **Do not invent traits or use generic words**; base them strictly on the text.
3. Provide translations in English for both the main value and sub-values.
4. Abstract meaning:
   - Do not simply repeat words unless they truly represent the ethical abstraction.
5. Do not invent meanings not supported by the text.
6. Prioritize values explicitly stated or directly implied by the text over general moral virtues.
 

Output rules (STRICT):
- Output ONLY valid JSON.
- Use ONLY these two fields:
  - "value" (string, one keyword only)
  - "sub_values" (list of strings)
- Do NOT include explanations, evidence, or extra text.
- Do NOT output multiple values.
- INPUT TEXT: :{INPUTTEXT}
Output format:
 
{{
  "value_ar": "string",
  "value_en": "string",
  "sub_values_ar": ["string"],
  "sub_values_en": ["string"]
}}"""
            )

        st.subheader("🔍 Model Output")
        st.code(response.text, language="json")


