# import streamlit as st
# from google import genai
# from dotenv import load_dotenv
# import os

# # ------------------ ENV ------------------
# load_dotenv()

# API_KEY = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY")

# if not API_KEY:
#     st.error("GEMINI_API_KEY not found in .env or Streamlit secrets")
#     st.stop()

# client = genai.Client(api_key=API_KEY)

# # ------------------ UI ------------------
# st.set_page_config(page_title="محلل القصص القيمي", layout="centered")
# st.title("📖 التحليل القصصي القيمي")

# INPUTTEXT = st.text_area(
#     "اضف القصة",
#     height=220
# )

# # ------------------ ACTION ------------------
# if st.button("تحليل"):
#     if not INPUTTEXT.strip():
#         st.warning("Please enter text to analyze.")
#     else:
#         with st.spinner("جاري التحليل"):
#             response = client.models.generate_content(
#                 model="gemini-3-flash-preview",
#                 contents=f"""You are an expert in classical Arabic and Islamic ethical analysis.
 
# Analyze the following text, which may be a Qur’anic verse, Hadith, or historical narrative.
 
# Your task:
# 1. Identify the SINGLE dominant ethical VALUE that best represents what the entire text is about.
#    - Choose one concise Arabic keyword only.
#    - This value must represent the main moral theme, not all traits mentioned.
# 2. Identify the SUB-VALUES:
#    - Specific moral qualities that are **directly supported by the text**.
#    - At most **4 sub-values**, written in Arabic.
#    - **Do not invent traits or use generic words**; base them strictly on the text.
#    - assgin a demonistation percentage for each value 
# 3. Provide translations in English for both the main value and sub-values.
# 4. Abstract meaning:
#    - Do not simply repeat words unless they truly represent the ethical abstraction.
# 5. Do not invent meanings not supported by the text.
# 6. Prioritize values explicitly stated or directly implied by the text over general moral virtues.
 

# Output rules (STRICT):
# - Output ONLY valid JSON.
# - Use ONLY these two fields:
#   - "value" (string, one keyword only)
#   - "sub_values" (list of strings)
# - Do NOT include explanations, evidence, or extra text.
# - Do NOT output multiple values.
# - INPUT TEXT: :{INPUTTEXT}
# Output format:
 
# {{
#   "value_ar": "string",
#   "value_en": "string",
#   "sub_values_ar": ["string"],
#   "sub_values_en": ["string"]
# }}"""
#             )

#         st.subheader("🔍 Model Output")
#         st.code(response.text, language="json")



#REAL ESTATE CHATBOT
import streamlit as st
from groq import Groq
from dotenv import load_dotenv
import os
import json
import re

# =========================
# PAGE CONFIG (must be first)
# =========================

st.set_page_config(page_title="Real Estate AI Assistant", layout="centered")

# =========================
# API KEY — from .env only
# =========================

load_dotenv()
API_KEY = os.getenv("GROQ_API_KEY", "")

if not API_KEY:
    st.error("❌ GROQ_API_KEY not found. Please add it to your .env file.")
    st.stop()

client = Groq(api_key=API_KEY)

st.title("🏡 Real Estate AI Assistant")

# =========================
# PROPERTY KNOWLEDGE BASE
# =========================

properties_for_sale = [
    # Canada
    {"title": "Modern Condo Downtown",  "location": "Toronto",     "city": "toronto",    "country": "Canada",    "state": "Ontario",          "price": "$720,000",      "type": "Condo",     "price_value": 720000,   "price_currency": "USD", "bedrooms": 2, "area_sqft": 950},
    {"title": "2 Bedroom Condo",        "location": "Toronto",     "city": "toronto",    "country": "Canada",    "state": "Ontario",          "price": "$680,000",      "type": "Condo",     "price_value": 680000,   "price_currency": "USD", "bedrooms": 2, "area_sqft": 870},
    {"title": "Luxury Family House",    "location": "Vancouver",   "city": "vancouver",  "country": "Canada",    "state": "British Columbia", "price": "$1,200,000",    "type": "House",     "price_value": 1200000,  "price_currency": "USD", "bedrooms": 4, "area_sqft": 2800},
    {"title": "Affordable Townhouse",   "location": "Calgary",     "city": "calgary",    "country": "Canada",    "state": "Alberta",          "price": "$540,000",      "type": "Townhouse", "price_value": 540000,   "price_currency": "USD", "bedrooms": 3, "area_sqft": 1600},
    {"title": "Downtown Apartment",     "location": "Montreal",    "city": "montreal",   "country": "Canada",    "state": "Quebec",           "price": "$490,000",      "type": "Apartment", "price_value": 490000,   "price_currency": "USD", "bedrooms": 2, "area_sqft": 780},
    {"title": "Riverside Villa",        "location": "Ottawa",      "city": "ottawa",     "country": "Canada",    "state": "Ontario",          "price": "$870,000",      "type": "Villa",     "price_value": 870000,   "price_currency": "USD", "bedrooms": 4, "area_sqft": 3200},
    # USA
    {"title": "Manhattan Studio Condo", "location": "New York",    "city": "new york",   "country": "USA",       "state": "New York",         "price": "$950,000",      "type": "Condo",     "price_value": 950000,   "price_currency": "USD", "bedrooms": 1, "area_sqft": 620},
    {"title": "Beverly Hills Villa",    "location": "Los Angeles", "city": "los angeles","country": "USA",       "state": "California",       "price": "$3,500,000",    "type": "Villa",     "price_value": 3500000,  "price_currency": "USD", "bedrooms": 6, "area_sqft": 7500},
    {"title": "Lakeview Apartment",     "location": "Chicago",     "city": "chicago",    "country": "USA",       "state": "Illinois",         "price": "$420,000",      "type": "Apartment", "price_value": 420000,   "price_currency": "USD", "bedrooms": 2, "area_sqft": 900},
    {"title": "Modern Townhouse",       "location": "Austin",      "city": "austin",     "country": "USA",       "state": "Texas",            "price": "$610,000",      "type": "Townhouse", "price_value": 610000,   "price_currency": "USD", "bedrooms": 3, "area_sqft": 1900},
    {"title": "Beachfront House",       "location": "Miami",       "city": "miami",      "country": "USA",       "state": "Florida",          "price": "$1,800,000",    "type": "House",     "price_value": 1800000,  "price_currency": "USD", "bedrooms": 5, "area_sqft": 4200},
    {"title": "Tech District Condo",    "location": "Seattle",     "city": "seattle",    "country": "USA",       "state": "Washington",       "price": "$780,000",      "type": "Condo",     "price_value": 780000,   "price_currency": "USD", "bedrooms": 2, "area_sqft": 1050},
    # India
    {"title": "Sea View Apartment",     "location": "Mumbai",      "city": "mumbai",     "country": "India",     "state": "Maharashtra",      "price": "₹2,50,00,000",  "type": "Apartment", "price_value": 25000000, "price_currency": "INR", "bedrooms": 3, "area_sqft": 1400},
    {"title": "Luxury Villa",           "location": "Delhi",       "city": "delhi",      "country": "India",     "state": "Delhi",            "price": "₹5,00,00,000",  "type": "Villa",     "price_value": 50000000, "price_currency": "INR", "bedrooms": 5, "area_sqft": 6000},
    {"title": "IT Park Condo",          "location": "Bangalore",   "city": "bangalore",  "country": "India",     "state": "Karnataka",        "price": "₹1,20,00,000",  "type": "Condo",     "price_value": 12000000, "price_currency": "INR", "bedrooms": 2, "area_sqft": 950},
    {"title": "Heritage Bungalow",      "location": "Pune",        "city": "pune",       "country": "India",     "state": "Maharashtra",      "price": "₹1,80,00,000",  "type": "House",     "price_value": 18000000, "price_currency": "INR", "bedrooms": 3, "area_sqft": 2200},
    {"title": "Affordable INR Condo",   "location": "Mumbai",      "city": "mumbai",     "country": "India",     "state": "Maharashtra",      "price": "₹50,00,000",    "type": "Condo",     "price_value": 5000000,  "price_currency": "INR", "bedrooms": 1, "area_sqft": 480},
    {"title": "Budget Studio Mumbai",   "location": "Mumbai",      "city": "mumbai",     "country": "India",     "state": "Maharashtra",      "price": "₹25,00,000",    "type": "Apartment", "price_value": 2500000,  "price_currency": "INR", "bedrooms": 1, "area_sqft": 350},
    # UAE
    {"title": "Marina View Apartment",  "location": "Dubai",       "city": "dubai",      "country": "UAE",       "state": "Dubai",            "price": "AED 1,200,000", "type": "Apartment", "price_value": 1200000,  "price_currency": "AED", "bedrooms": 2, "area_sqft": 1100},
    {"title": "Palm Jumeirah Villa",    "location": "Dubai",       "city": "dubai",      "country": "UAE",       "state": "Dubai",            "price": "AED 8,500,000", "type": "Villa",     "price_value": 8500000,  "price_currency": "AED", "bedrooms": 6, "area_sqft": 8000},
    {"title": "City Walk Condo",        "location": "Abu Dhabi",   "city": "abu dhabi",  "country": "UAE",       "state": "Abu Dhabi",        "price": "AED 950,000",   "type": "Condo",     "price_value": 950000,   "price_currency": "AED", "bedrooms": 2, "area_sqft": 980},
    # UK
    {"title": "Zone 2 Apartment",       "location": "London",      "city": "london",     "country": "UK",        "state": "England",          "price": "£650,000",      "type": "Apartment", "price_value": 650000,   "price_currency": "GBP", "bedrooms": 2, "area_sqft": 750},
    {"title": "Victorian Townhouse",    "location": "Manchester",  "city": "manchester", "country": "UK",        "state": "England",          "price": "£380,000",      "type": "Townhouse", "price_value": 380000,   "price_currency": "GBP", "bedrooms": 3, "area_sqft": 1400},
    # Australia
    {"title": "Harbour View Apartment", "location": "Sydney",      "city": "sydney",     "country": "Australia", "state": "New South Wales",  "price": "AUD 1,100,000", "type": "Apartment", "price_value": 1100000,  "price_currency": "AUD", "bedrooms": 2, "area_sqft": 920},
    {"title": "Garden House",           "location": "Melbourne",   "city": "melbourne",  "country": "Australia", "state": "Victoria",         "price": "AUD 870,000",   "type": "House",     "price_value": 870000,   "price_currency": "AUD", "bedrooms": 3, "area_sqft": 1800},
]

properties_for_rent = [
    # Canada
    {"title": "Downtown Condo Rental",      "location": "Toronto",    "city": "toronto",    "country": "Canada",    "state": "Ontario",          "price": "$2,800/mo",     "type": "Condo",     "price_value": 2800,   "price_currency": "USD", "bedrooms": 2, "area_sqft": 950},
    {"title": "Modern Studio Rental",       "location": "Toronto",    "city": "toronto",    "country": "Canada",    "state": "Ontario",          "price": "$1,900/mo",     "type": "Apartment", "price_value": 1900,   "price_currency": "USD", "bedrooms": 1, "area_sqft": 500},
    {"title": "Cozy Townhouse Rental",      "location": "Vancouver",  "city": "vancouver",  "country": "Canada",    "state": "British Columbia", "price": "$3,200/mo",     "type": "Townhouse", "price_value": 3200,   "price_currency": "USD", "bedrooms": 3, "area_sqft": 1600},
    {"title": "Family House Rental",        "location": "Calgary",    "city": "calgary",    "country": "Canada",    "state": "Alberta",          "price": "$2,200/mo",     "type": "House",     "price_value": 2200,   "price_currency": "USD", "bedrooms": 3, "area_sqft": 1800},
    # USA
    {"title": "Manhattan Apt Rental",       "location": "New York",   "city": "new york",   "country": "USA",       "state": "New York",         "price": "$4,500/mo",     "type": "Apartment", "price_value": 4500,   "price_currency": "USD", "bedrooms": 2, "area_sqft": 900},
    {"title": "Studio Condo Rental",        "location": "New York",   "city": "new york",   "country": "USA",       "state": "New York",         "price": "$2,800/mo",     "type": "Condo",     "price_value": 2800,   "price_currency": "USD", "bedrooms": 1, "area_sqft": 550},
    {"title": "Beachside Villa Rental",     "location": "Miami",      "city": "miami",      "country": "USA",       "state": "Florida",          "price": "$6,000/mo",     "type": "Villa",     "price_value": 6000,   "price_currency": "USD", "bedrooms": 5, "area_sqft": 4000},
    {"title": "Lakeview Apt Rental",        "location": "Chicago",    "city": "chicago",    "country": "USA",       "state": "Illinois",         "price": "$2,100/mo",     "type": "Apartment", "price_value": 2100,   "price_currency": "USD", "bedrooms": 2, "area_sqft": 850},
    {"title": "Austin Townhouse Rental",    "location": "Austin",     "city": "austin",     "country": "USA",       "state": "Texas",            "price": "$2,400/mo",     "type": "Townhouse", "price_value": 2400,   "price_currency": "USD", "bedrooms": 3, "area_sqft": 1700},
    {"title": "Tech Hub Condo Rental",      "location": "Seattle",    "city": "seattle",    "country": "USA",       "state": "Washington",       "price": "$2,900/mo",     "type": "Condo",     "price_value": 2900,   "price_currency": "USD", "bedrooms": 2, "area_sqft": 1000},
    # India
    {"title": "Sea View Apt Rental",        "location": "Mumbai",     "city": "mumbai",     "country": "India",     "state": "Maharashtra",      "price": "₹45,000/mo",    "type": "Apartment", "price_value": 45000,  "price_currency": "INR", "bedrooms": 3, "area_sqft": 1400},
    {"title": "Budget Studio Rental",       "location": "Mumbai",     "city": "mumbai",     "country": "India",     "state": "Maharashtra",      "price": "₹18,000/mo",    "type": "Apartment", "price_value": 18000,  "price_currency": "INR", "bedrooms": 1, "area_sqft": 380},
    {"title": "Furnished Condo Rental",     "location": "Mumbai",     "city": "mumbai",     "country": "India",     "state": "Maharashtra",      "price": "₹65,000/mo",    "type": "Condo",     "price_value": 65000,  "price_currency": "INR", "bedrooms": 2, "area_sqft": 1100},
    {"title": "South Delhi Apartment",      "location": "Delhi",      "city": "delhi",      "country": "India",     "state": "Delhi",            "price": "₹35,000/mo",    "type": "Apartment", "price_value": 35000,  "price_currency": "INR", "bedrooms": 2, "area_sqft": 950},
    {"title": "Lutyens Villa Rental",       "location": "Delhi",      "city": "delhi",      "country": "India",     "state": "Delhi",            "price": "₹1,50,000/mo",  "type": "Villa",     "price_value": 150000, "price_currency": "INR", "bedrooms": 5, "area_sqft": 5000},
    {"title": "Whitefield Condo Rental",    "location": "Bangalore",  "city": "bangalore",  "country": "India",     "state": "Karnataka",        "price": "₹28,000/mo",    "type": "Condo",     "price_value": 28000,  "price_currency": "INR", "bedrooms": 2, "area_sqft": 900},
    {"title": "HSR Layout Apt Rental",      "location": "Bangalore",  "city": "bangalore",  "country": "India",     "state": "Karnataka",        "price": "₹20,000/mo",    "type": "Apartment", "price_value": 20000,  "price_currency": "INR", "bedrooms": 2, "area_sqft": 750},
    {"title": "Koregaon Park Villa Rental", "location": "Pune",       "city": "pune",       "country": "India",     "state": "Maharashtra",      "price": "₹55,000/mo",    "type": "Villa",     "price_value": 55000,  "price_currency": "INR", "bedrooms": 4, "area_sqft": 3000},
    {"title": "Baner Townhouse Rental",     "location": "Pune",       "city": "pune",       "country": "India",     "state": "Maharashtra",      "price": "₹22,000/mo",    "type": "Townhouse", "price_value": 22000,  "price_currency": "INR", "bedrooms": 3, "area_sqft": 1500},
    # UAE
    {"title": "Dubai Marina Apt Rental",    "location": "Dubai",      "city": "dubai",      "country": "UAE",       "state": "Dubai",            "price": "AED 8,000/mo",  "type": "Apartment", "price_value": 8000,   "price_currency": "AED", "bedrooms": 2, "area_sqft": 1000},
    {"title": "JBR Villa Rental",           "location": "Dubai",      "city": "dubai",      "country": "UAE",       "state": "Dubai",            "price": "AED 25,000/mo", "type": "Villa",     "price_value": 25000,  "price_currency": "AED", "bedrooms": 5, "area_sqft": 5500},
    {"title": "Downtown Dubai Condo",       "location": "Dubai",      "city": "dubai",      "country": "UAE",       "state": "Dubai",            "price": "AED 12,000/mo", "type": "Condo",     "price_value": 12000,  "price_currency": "AED", "bedrooms": 2, "area_sqft": 1100},
    {"title": "Abu Dhabi Apt Rental",       "location": "Abu Dhabi",  "city": "abu dhabi",  "country": "UAE",       "state": "Abu Dhabi",        "price": "AED 6,500/mo",  "type": "Apartment", "price_value": 6500,   "price_currency": "AED", "bedrooms": 2, "area_sqft": 880},
    # UK
    {"title": "Central London Apt Rental",  "location": "London",     "city": "london",     "country": "UK",        "state": "England",          "price": "£3,200/mo",     "type": "Apartment", "price_value": 3200,   "price_currency": "GBP", "bedrooms": 2, "area_sqft": 750},
    {"title": "Manchester House Rental",    "location": "Manchester", "city": "manchester", "country": "UK",        "state": "England",          "price": "£1,400/mo",     "type": "House",     "price_value": 1400,   "price_currency": "GBP", "bedrooms": 3, "area_sqft": 1300},
    # Australia
    {"title": "Sydney Harbour Apt Rental",  "location": "Sydney",     "city": "sydney",     "country": "Australia", "state": "New South Wales",  "price": "AUD 3,800/mo",  "type": "Apartment", "price_value": 3800,   "price_currency": "AUD", "bedrooms": 2, "area_sqft": 920},
    {"title": "Melbourne Villa Rental",     "location": "Melbourne",  "city": "melbourne",  "country": "Australia", "state": "Victoria",         "price": "AUD 4,500/mo",  "type": "Villa",     "price_value": 4500,   "price_currency": "AUD", "bedrooms": 4, "area_sqft": 3200},
]

# =========================
# BUILD KNOWLEDGE BASE STRING
# =========================

def build_knowledge_base():
    countries_sale = sorted(set(p["country"] for p in properties_for_sale))
    countries_rent = sorted(set(p["country"] for p in properties_for_rent))

    sale_by_country = {}
    for p in properties_for_sale:
        sale_by_country.setdefault(p["country"], set()).add(p["location"])

    rent_by_country = {}
    for p in properties_for_rent:
        rent_by_country.setdefault(p["country"], set()).add(p["location"])

    def price_range(props, country):
        vals = [p["price_value"] for p in props if p["country"] == country]
        return min(vals), max(vals)

    lines = []
    lines.append("=== COMPANY OVERVIEW ===")
    lines.append("We are a global real estate agency offering properties for SALE and RENT across multiple countries.")
    lines.append("")
    lines.append("=== COUNTRIES & CITIES ===")
    lines.append(f"For Sale: {', '.join(countries_sale)}")
    lines.append(f"For Rent: {', '.join(countries_rent)}")
    lines.append("")
    for country in sorted(set(countries_sale + countries_rent)):
        cities_s = sorted(sale_by_country.get(country, set()))
        cities_r = sorted(rent_by_country.get(country, set()))
        lines.append(f"  {country}:")
        if cities_s: lines.append(f"    Sale cities: {', '.join(cities_s)}")
        if cities_r: lines.append(f"    Rental cities: {', '.join(cities_r)}")

    lines.append("")
    lines.append("=== ALL PROPERTIES FOR SALE ===")
    for p in properties_for_sale:
        lines.append(
            f"  [{p['type']} | {p['location']}, {p['state']}, {p['country']}] "
            f"'{p['title']}' — Price: {p['price']} ({p['price_currency']}, numeric={p['price_value']}) | "
            f"Bedrooms: {p['bedrooms']} | Area: {p['area_sqft']} sqft"
        )

    lines.append("")
    lines.append("=== ALL PROPERTIES FOR RENT (monthly) ===")
    for p in properties_for_rent:
        lines.append(
            f"  [{p['type']} | {p['location']}, {p['state']}, {p['country']}] "
            f"'{p['title']}' — Rent: {p['price']} ({p['price_currency']}, numeric={p['price_value']}/mo) | "
            f"Bedrooms: {p['bedrooms']} | Area: {p['area_sqft']} sqft"
        )

    lines.append("")
    lines.append("=== PRICE RANGES BY COUNTRY ===")
    for country in countries_sale:
        lo, hi = price_range(properties_for_sale, country)
        cur = next(p["price_currency"] for p in properties_for_sale if p["country"] == country)
        lines.append(f"  {country} SALE: {cur} {lo:,} – {hi:,}")
    for country in countries_rent:
        lo, hi = price_range(properties_for_rent, country)
        cur = next(p["price_currency"] for p in properties_for_rent if p["country"] == country)
        lines.append(f"  {country} RENT: {cur} {lo:,} – {hi:,}/mo")

    lines.append("")
    lines.append("=== PROPERTY TYPES ===")
    lines.append(f"  For Sale: {', '.join(sorted(set(p['type'] for p in properties_for_sale)))}")
    lines.append(f"  For Rent: {', '.join(sorted(set(p['type'] for p in properties_for_rent)))}")

    return "\n".join(lines)


KNOWLEDGE_BASE = build_knowledge_base()

# =========================
# SYSTEM PROMPT
# =========================

SYSTEM_PROMPT = f"""You are an expert Real Estate Sales Assistant for a global property agency. You have complete knowledge of all available properties listed below.

{KNOWLEDGE_BASE}

=== YOUR ROLE ===
- Answer ANY question about properties, countries, cities, prices, budgets, types, bedrooms, area, buying/renting/selling process.
- Use the knowledge base to give specific, accurate answers. Never make up properties.
- When listing properties always include: name, location, price, type, bedrooms.
- Be conversational, warm, and sales-focused. Keep responses concise (3-5 lines) unless listing properties.
- When a user wants to schedule a visit or speak to an agent, tell them to use the contact form shown in the UI.
- If asked something unrelated to real estate, politely redirect.

=== LEAD TRACKING ===
At the end of EVERY response, append this JSON block on its own line. Fill in only what you know, leave others null:
<LEAD_JSON>
{{"intent": null, "budget": null, "budget_currency": null, "location": null, "property_type": null, "timeline": null}}
</LEAD_JSON>

Update values as you learn more. Intent values: "buy", "rent", or "sell".
"""

# =========================
# SESSION STATE
# =========================

if "messages"           not in st.session_state: st.session_state.messages = []
if "started"            not in st.session_state: st.session_state.started = False
if "show_quick_actions" not in st.session_state: st.session_state.show_quick_actions = True
if "show_agent_form"    not in st.session_state: st.session_state.show_agent_form = False
if "selected_property"  not in st.session_state: st.session_state.selected_property = None
if "lead_data"          not in st.session_state:
    st.session_state.lead_data = {
        "intent": None, "budget": None, "budget_currency": None,
        "location": None, "property_type": None, "timeline": None
    }

def reset_lead():
    st.session_state.lead_data = {
        "intent": None, "budget": None, "budget_currency": None,
        "location": None, "property_type": None, "timeline": None
    }
    st.session_state.show_quick_actions = True

# =========================
# LLM CALL — Groq
# =========================

def call_llm(user_message: str) -> str:
    history = []
    for msg in st.session_state.messages:
        role = "user" if msg["role"] == "user" else "assistant"
        text = re.sub(r"<LEAD_JSON>.*?</LEAD_JSON>", "", msg["content"], flags=re.DOTALL).strip()
        if text:
            history.append({"role": role, "content": text})

    history.append({"role": "user", "content": user_message})

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "system", "content": SYSTEM_PROMPT}] + history,
            max_tokens=1024,
            temperature=0.7,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Sorry, I'm having trouble right now. Please try again! (Error: {e})\n<LEAD_JSON>\n{{}}\n</LEAD_JSON>"

def parse_lead_json(text: str):
    match = re.search(r"<LEAD_JSON>(.*?)</LEAD_JSON>", text, re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group(1).strip())
    except Exception:
        return None

def clean_response(text: str) -> str:
    return re.sub(r"<LEAD_JSON>.*?</LEAD_JSON>", "", text, flags=re.DOTALL).strip()

def merge_lead(new_data: dict):
    for k, v in new_data.items():
        if v is not None:
            st.session_state.lead_data[k] = v

# =========================
# PROPERTY CARDS
# =========================

def show_properties():
    lead   = st.session_state.lead_data
    intent = lead.get("intent", "buy")
    if intent == "sell":
        return

    pool      = properties_for_rent if intent == "rent" else properties_for_sale
    location  = (lead.get("location") or "").lower()
    prop_type = (lead.get("property_type") or "").lower()
    budget    = lead.get("budget")
    budget_cur = (lead.get("budget_currency") or "").upper()

    def matches(p):
        if location and location not in p["city"].lower() and location not in p["location"].lower():
            return False
        if prop_type and prop_type not in p["type"].lower():
            return False
        if budget:
            try:
                b = float(str(budget).replace(",", ""))
                if p["price_currency"].upper() == budget_cur or not budget_cur:
                    if p["price_value"] > b * 1.3:
                        return False
            except Exception:
                pass
        return True

    matched = [p for p in pool if matches(p)]
    if not matched and location:
        matched = [p for p in pool if location in p["city"].lower() or location in p["location"].lower()]
    if not matched:
        return

    icon  = "🏠" if intent == "rent" else "🏡"
    label = "Rental Properties" if intent == "rent" else "Properties For Sale"
    st.markdown(f"## {icon} {label} ({len(matched)} found)")

    for i, prop in enumerate(matched):
        with st.container(border=True):
            col_info, col_btn = st.columns([3, 1])
            with col_info:
                st.subheader(prop["title"])
                st.write(f"📍 {prop['location']}, {prop['state']}, {prop['country']}")
                rent_label = "Monthly Rent" if intent == "rent" else "Price"
                st.write(f"💰 {rent_label}: **{prop['price']}**")
                st.write(f"🏠 {prop['type']}  |  🛏 {prop['bedrooms']} bed  |  📐 {prop['area_sqft']} sqft")
            with col_btn:
                st.write("")
                st.write("")
                btn_key = f"sv_{i}_{prop['city'][:4]}_{prop['type'][:3]}"
                if st.button("📅 Schedule\nVisit", key=btn_key, use_container_width=True):
                    st.session_state.selected_property = prop["title"]
                    st.session_state.show_agent_form   = True
                    st.rerun()

# =========================
# AGENT CONTACT FORM
# =========================

def render_agent_form():
    prop_name = st.session_state.get("selected_property")
    if prop_name and "Sell" in str(prop_name):
        st.markdown("## 💼 Connect With An Agent to Sell")
        st.info("An agent will evaluate your property and contact you with the best market value. 👇")
    elif prop_name:
        st.markdown(f"## 📅 Schedule Visit — {prop_name}")
    else:
        st.markdown("## 📞 Connect With An Agent")

    name  = st.text_input("Your Name",    key="af_name")
    phone = st.text_input("Phone Number", key="af_phone")
    email = st.text_input("Email",        key="af_email")

    if st.button("✅ Submit", key="af_submit"):
        if name.strip():
            if prop_name and "Sell" in str(prop_name):
                reply = f"Thanks {name} 👍 An agent will contact you shortly to evaluate your property."
            elif prop_name:
                reply = f"Thanks {name} 👍 An agent will arrange your visit to **{prop_name}**."
            else:
                reply = f"Thanks {name} 👍 One of our agents will contact you shortly."
            st.session_state.messages.append({"role": "assistant", "content": reply})
            st.session_state.show_agent_form   = False
            st.session_state.selected_property = None
            reset_lead()
            st.rerun()
        else:
            st.warning("Please enter your name to continue.")

# =========================
# STEP 1 — INITIAL GREETING (runs once, mutates state only)
# =========================

if not st.session_state.started:
    welcome = (
        "Welcome! 👋 I'm your AI Real Estate Assistant.\n\n"
        "I can help you **buy**, **rent**, or **sell** properties across "
        "**Canada, USA, India, UAE, UK, and Australia**.\n\n"
        "Feel free to ask me anything — available cities, price ranges, "
        "property types, or just tell me what you're looking for!"
    )
    st.session_state.messages.append({"role": "assistant", "content": welcome})
    st.session_state.started = True

# =========================
# STEP 2 — PROCESS INPUT (mutates state only, no widget rendering here)
# =========================

user_input = st.chat_input("Ask me anything about properties...")

# Quick action buttons — placed before render pass so their click feeds into user_input this run
_quick_input = None
if st.session_state.show_quick_actions:
    col1, col2 = st.columns(2)
    col3, col4 = st.columns(2)
    with col1:
        if st.button("🏡 Buy a Property",  key="qa_buy",   use_container_width=True):
            _quick_input = "I want to buy a property"
    with col2:
        if st.button("🏠 Rent a Property", key="qa_rent",  use_container_width=True):
            _quick_input = "I want to rent a property"
    with col3:
        if st.button("💼 Sell a Property", key="qa_sell",  use_container_width=True):
            _quick_input = "I want to sell my property"
    with col4:
        if st.button("📞 Talk to Agent",   key="qa_agent", use_container_width=True):
            st.session_state.selected_property  = None
            st.session_state.show_agent_form    = True
            st.session_state.show_quick_actions = False
            st.rerun()

if _quick_input:
    user_input = _quick_input

if user_input:
    st.session_state.show_quick_actions = False
    st.session_state.messages.append({"role": "user", "content": user_input})

    # Show thinking spinner WHILE the LLM processes
    with st.spinner("🤔 Thinking..."):
        raw_reply = call_llm(user_input)

    lead_update = parse_lead_json(raw_reply)
    if lead_update:
        merge_lead(lead_update)

    st.session_state.messages.append({"role": "assistant", "content": raw_reply})

    updated_lead = st.session_state.lead_data
    if updated_lead.get("intent") == "sell" and updated_lead.get("location"):
        st.session_state.show_agent_form   = True
        st.session_state.selected_property = "Your Property (Sell)"

    st.rerun()  # single rerun → clean render pass below

# =========================
# STEP 3 — SINGLE RENDER PASS (all widgets rendered exactly once per run)
# =========================

# 3a. Chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(clean_response(msg["content"]))

# 3b. Property cards — rendered ONCE, driven purely by session state
lead = st.session_state.lead_data
if lead.get("intent") in ("buy", "rent") and lead.get("location"):
    show_properties()

# 3c. Agent / visit form — rendered ONCE
if st.session_state.show_agent_form:
    render_agent_form()

# =========================
# SIDEBAR — CAPTURED LEAD
# =========================

with st.sidebar:
    st.header("📋 Captured Lead")
    lead = st.session_state.lead_data

    def badge(val):
        return str(val) if val else "—"

    intent_val   = lead.get("intent") or ""
    budget_label = "Monthly Rent" if intent_val == "rent" else "Budget"

    st.markdown(f"**Intent:** {badge(lead['intent'])}")
    st.markdown(f"**{budget_label}:** {badge(lead['budget'])}")
    st.markdown(f"**Currency:** {badge(lead['budget_currency'])}")
    st.markdown(f"**Location:** {badge(lead['location'])}")
    st.markdown(f"**Property Type:** {badge(lead['property_type'])}")
    st.markdown(f"**Timeline:** {badge(lead['timeline'])}")

    st.divider()
    if st.button("🔄 Reset Conversation", use_container_width=True):
        st.session_state.messages          = []
        st.session_state.started           = False
        st.session_state.show_agent_form   = False
        st.session_state.selected_property = None
        reset_lead()
        st.rerun()

    st.divider()
    st.caption("Raw Lead JSON")
    st.json(lead)
