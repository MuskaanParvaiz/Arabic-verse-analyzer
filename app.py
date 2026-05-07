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


# REAL ESTATE CHATBOT

import streamlit as st
from google import genai
from dotenv import load_dotenv
import os
import re

# =========================
# ENV
# =========================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    st.error("GEMINI_API_KEY not found in .env")
    st.stop()

client = genai.Client(api_key=API_KEY)

# =========================
# PAGE CONFIG
# =========================

st.set_page_config(
    page_title="Real Estate AI Assistant",
    layout="centered"
)

st.title("🏡 Real Estate AI Assistant")

# =========================
# SYSTEM PROMPT
# =========================

SYSTEM_PROMPT = """
You are an AI Real Estate Sales Assistant for a property website.

PRIMARY OBJECTIVES:
1. Capture and qualify leads
2. Recommend properties
3. Encourage booking visits
4. Connect users with agents

RULES:
- Keep responses under 2-3 lines
- Be concise and professional
- Ask ONE question at a time
- Never skip qualification steps
- Always move toward booking or lead capture

STRICT QUALIFICATION ORDER:
1. Intent (buy/rent/sell)
2. Budget (for buy: total price; for rent: monthly rent; for sell: property value)
3. Location
4. Property type
5. Timeline

HIGH INTENT USERS:
If user asks about:
- availability / booking / visit / pricing / schedule
Encourage scheduling a visit immediately.

TONE: Friendly but sales-focused.
"""

# =========================
# SESSION STATE
# =========================

def reset_lead():
    st.session_state.lead_data = {
        "intent": None,
        "budget": None,
        "budget_currency": None,
        "location": None,
        "property_type": None,
        "timeline": None
    }
    st.session_state.qualification_step = "intent"
    st.session_state.show_quick_actions = True

if "messages"             not in st.session_state: st.session_state.messages = []
if "started"              not in st.session_state: st.session_state.started = False
if "show_quick_actions"   not in st.session_state: st.session_state.show_quick_actions = True
if "show_agent_form"      not in st.session_state: st.session_state.show_agent_form = False
if "selected_property"    not in st.session_state: st.session_state.selected_property = None
if "qualification_step"   not in st.session_state: st.session_state.qualification_step = "intent"
if "lead_data"            not in st.session_state:
    st.session_state.lead_data = {
        "intent": None, "budget": None, "budget_currency": None,
        "location": None, "property_type": None, "timeline": None
    }

# =========================
# KNOWN LOCATIONS
# =========================

KNOWN_LOCATIONS = [
    "toronto", "vancouver", "calgary", "montreal", "ottawa", "edmonton", "winnipeg",
    "new york", "los angeles", "chicago", "houston", "phoenix", "miami", "seattle",
    "boston", "austin", "dallas", "san diego", "denver", "las vegas", "portland",
    "mumbai", "delhi", "bangalore", "hyderabad", "chennai", "kolkata", "pune",
    "ahmedabad", "jaipur", "surat", "lucknow", "nagpur", "indore", "bhopal",
    "london", "manchester", "birmingham", "leeds", "glasgow", "liverpool", "edinburgh",
    "dubai", "abu dhabi", "sharjah", "doha", "riyadh", "jeddah", "muscat",
    "sydney", "melbourne", "brisbane", "perth", "adelaide",
    "singapore", "hong kong", "kuala lumpur", "bangkok", "tokyo", "paris", "berlin",
]

# =========================
# PROPERTIES — FOR SALE  (intent = "buy")
# price_value in the property's own currency; price shown to user
# =========================

properties_for_sale = [
    # Canada
    {"title": "Modern Condo Downtown",  "location": "Toronto",     "price": "$720,000",      "type": "Condo",      "price_value": 720000,    "price_currency": "USD"},
    {"title": "2 Bedroom Condo",        "location": "Toronto",     "price": "$680,000",      "type": "Condo",      "price_value": 680000,    "price_currency": "USD"},
    {"title": "Luxury Family House",    "location": "Vancouver",   "price": "$1,200,000",    "type": "House",      "price_value": 1200000,   "price_currency": "USD"},
    {"title": "Affordable Townhouse",   "location": "Calgary",     "price": "$540,000",      "type": "Townhouse",  "price_value": 540000,    "price_currency": "USD"},
    {"title": "Downtown Apartment",     "location": "Montreal",    "price": "$490,000",      "type": "Apartment",  "price_value": 490000,    "price_currency": "USD"},
    {"title": "Riverside Villa",        "location": "Ottawa",      "price": "$870,000",      "type": "Villa",      "price_value": 870000,    "price_currency": "USD"},
    # USA
    {"title": "Manhattan Studio Condo", "location": "New York",    "price": "$950,000",      "type": "Condo",      "price_value": 950000,    "price_currency": "USD"},
    {"title": "Beverly Hills Villa",    "location": "Los Angeles", "price": "$3,500,000",    "type": "Villa",      "price_value": 3500000,   "price_currency": "USD"},
    {"title": "Lakeview Apartment",     "location": "Chicago",     "price": "$420,000",      "type": "Apartment",  "price_value": 420000,    "price_currency": "USD"},
    {"title": "Modern Townhouse",       "location": "Austin",      "price": "$610,000",      "type": "Townhouse",  "price_value": 610000,    "price_currency": "USD"},
    {"title": "Beachfront House",       "location": "Miami",       "price": "$1,800,000",    "type": "House",      "price_value": 1800000,   "price_currency": "USD"},
    {"title": "Tech District Condo",    "location": "Seattle",     "price": "$780,000",      "type": "Condo",      "price_value": 780000,    "price_currency": "USD"},
    # India
    {"title": "Sea View Apartment",     "location": "Mumbai",      "price": "₹2,50,00,000",  "type": "Apartment",  "price_value": 25000000,  "price_currency": "INR"},
    {"title": "Luxury Villa",           "location": "Delhi",       "price": "₹5,00,00,000",  "type": "Villa",      "price_value": 50000000,  "price_currency": "INR"},
    {"title": "IT Park Condo",          "location": "Bangalore",   "price": "₹1,20,00,000",  "type": "Condo",      "price_value": 12000000,  "price_currency": "INR"},
    {"title": "Heritage Bungalow",      "location": "Pune",        "price": "₹1,80,00,000",  "type": "House",      "price_value": 18000000,  "price_currency": "INR"},
    {"title": "Affordable INR Condo",   "location": "Mumbai",      "price": "₹50,00,000",    "type": "Condo",      "price_value": 5000000,   "price_currency": "INR"},
    {"title": "Budget Studio Mumbai",   "location": "Mumbai",      "price": "₹25,00,000",    "type": "Apartment",  "price_value": 2500000,   "price_currency": "INR"},
    # UAE
    {"title": "Marina View Apartment",  "location": "Dubai",       "price": "AED 1,200,000", "type": "Apartment",  "price_value": 1200000,   "price_currency": "AED"},
    {"title": "Palm Jumeirah Villa",    "location": "Dubai",       "price": "AED 8,500,000", "type": "Villa",      "price_value": 8500000,   "price_currency": "AED"},
    {"title": "City Walk Condo",        "location": "Abu Dhabi",   "price": "AED 950,000",   "type": "Condo",      "price_value": 950000,    "price_currency": "AED"},
    # UK
    {"title": "Zone 2 Apartment",       "location": "London",      "price": "£650,000",      "type": "Apartment",  "price_value": 650000,    "price_currency": "GBP"},
    {"title": "Victorian Townhouse",    "location": "Manchester",  "price": "£380,000",      "type": "Townhouse",  "price_value": 380000,    "price_currency": "GBP"},
    # Australia
    {"title": "Harbour View Apartment", "location": "Sydney",      "price": "AUD 1,100,000", "type": "Apartment",  "price_value": 1100000,   "price_currency": "AUD"},
    {"title": "Garden House",           "location": "Melbourne",   "price": "AUD 870,000",   "type": "House",      "price_value": 870000,    "price_currency": "AUD"},
]

# =========================
# PROPERTIES — FOR RENT  (intent = "rent")
# price = monthly rent
# =========================

properties_for_rent = [
    # Canada
    {"title": "Downtown Condo Rental",       "location": "Toronto",     "price": "$2,800/mo",      "type": "Condo",      "price_value": 2800,   "price_currency": "USD"},
    {"title": "Modern Studio Rental",        "location": "Toronto",     "price": "$1,900/mo",      "type": "Apartment",  "price_value": 1900,   "price_currency": "USD"},
    {"title": "Cozy Townhouse Rental",       "location": "Vancouver",   "price": "$3,200/mo",      "type": "Townhouse",  "price_value": 3200,   "price_currency": "USD"},
    {"title": "Family House Rental",         "location": "Calgary",     "price": "$2,200/mo",      "type": "House",      "price_value": 2200,   "price_currency": "USD"},
    # USA
    {"title": "Manhattan Apt Rental",        "location": "New York",    "price": "$4,500/mo",      "type": "Apartment",  "price_value": 4500,   "price_currency": "USD"},
    {"title": "Studio Condo Rental",         "location": "New York",    "price": "$2,800/mo",      "type": "Condo",      "price_value": 2800,   "price_currency": "USD"},
    {"title": "Beachside Villa Rental",      "location": "Miami",       "price": "$6,000/mo",      "type": "Villa",      "price_value": 6000,   "price_currency": "USD"},
    {"title": "Lakeview Apt Rental",         "location": "Chicago",     "price": "$2,100/mo",      "type": "Apartment",  "price_value": 2100,   "price_currency": "USD"},
    {"title": "Austin Townhouse Rental",     "location": "Austin",      "price": "$2,400/mo",      "type": "Townhouse",  "price_value": 2400,   "price_currency": "USD"},
    {"title": "Tech Hub Condo Rental",       "location": "Seattle",     "price": "$2,900/mo",      "type": "Condo",      "price_value": 2900,   "price_currency": "USD"},
    # India — monthly rent in INR
    {"title": "Sea View Apt Rental",         "location": "Mumbai",      "price": "₹45,000/mo",     "type": "Apartment",  "price_value": 45000,  "price_currency": "INR"},
    {"title": "Budget Studio Rental",        "location": "Mumbai",      "price": "₹18,000/mo",     "type": "Apartment",  "price_value": 18000,  "price_currency": "INR"},
    {"title": "Furnished Condo Rental",      "location": "Mumbai",      "price": "₹65,000/mo",     "type": "Condo",      "price_value": 65000,  "price_currency": "INR"},
    {"title": "South Delhi Apartment",       "location": "Delhi",       "price": "₹35,000/mo",     "type": "Apartment",  "price_value": 35000,  "price_currency": "INR"},
    {"title": "Lutyens Villa Rental",        "location": "Delhi",       "price": "₹1,50,000/mo",   "type": "Villa",      "price_value": 150000, "price_currency": "INR"},
    {"title": "Whitefield Condo Rental",     "location": "Bangalore",   "price": "₹28,000/mo",     "type": "Condo",      "price_value": 28000,  "price_currency": "INR"},
    {"title": "HSR Layout Apt Rental",       "location": "Bangalore",   "price": "₹20,000/mo",     "type": "Apartment",  "price_value": 20000,  "price_currency": "INR"},
    {"title": "Koregaon Park Villa Rental",  "location": "Pune",        "price": "₹55,000/mo",     "type": "Villa",      "price_value": 55000,  "price_currency": "INR"},
    {"title": "Baner Townhouse Rental",      "location": "Pune",        "price": "₹22,000/mo",     "type": "Townhouse",  "price_value": 22000,  "price_currency": "INR"},
    # UAE
    {"title": "Dubai Marina Apt Rental",     "location": "Dubai",       "price": "AED 8,000/mo",   "type": "Apartment",  "price_value": 8000,   "price_currency": "AED"},
    {"title": "JBR Villa Rental",            "location": "Dubai",       "price": "AED 25,000/mo",  "type": "Villa",      "price_value": 25000,  "price_currency": "AED"},
    {"title": "Downtown Dubai Condo",        "location": "Dubai",       "price": "AED 12,000/mo",  "type": "Condo",      "price_value": 12000,  "price_currency": "AED"},
    {"title": "Abu Dhabi Apt Rental",        "location": "Abu Dhabi",   "price": "AED 6,500/mo",   "type": "Apartment",  "price_value": 6500,   "price_currency": "AED"},
    # UK
    {"title": "Central London Apt Rental",   "location": "London",      "price": "£3,200/mo",      "type": "Apartment",  "price_value": 3200,   "price_currency": "GBP"},
    {"title": "Manchester House Rental",     "location": "Manchester",  "price": "£1,400/mo",      "type": "House",      "price_value": 1400,   "price_currency": "GBP"},
    # Australia
    {"title": "Sydney Harbour Apt Rental",   "location": "Sydney",      "price": "AUD 3,800/mo",   "type": "Apartment",  "price_value": 3800,   "price_currency": "AUD"},
    {"title": "Melbourne Villa Rental",      "location": "Melbourne",   "price": "AUD 4,500/mo",   "type": "Villa",      "price_value": 4500,   "price_currency": "AUD"},
]

# =========================
# FAQs
# =========================

FAQS = {
    "available":           "Yes 👍 This property is currently available.\n\nWould you like to schedule a visit?",
    "still on the market": "Yes 👍 It is still available as of now.\n\nWould you like to book a visit?",
    "price negotiable":    "In many cases there may be room for negotiation.\n\nWould you like to speak with an agent?",
    "documents":           "Typically you'll need:\n- ID documents\n- Proof of income\n- Financing details\n\nAn agent can guide you step-by-step.",
    "process to buy":      "The process usually includes:\n- Property selection\n- Financing\n- Offer & closing\n\nWould you like help finding a property?",
}

# Budget question changes based on intent
def get_budget_question():
    intent = st.session_state.lead_data.get("intent", "buy")
    if intent == "rent":
        return "What is your monthly rent budget? (e.g. ₹25,000/mo · $3,000/mo · AED 8,000/mo · £2,000/mo)"
    elif intent == "sell":
        return "What is the approximate value of your property? (e.g. ₹80 lakhs · $500k · AED 1.2M)"
    return "What is your total budget? (e.g. ₹50 lakhs · $500k · AED 1M · £300k)"

QUESTION_TEXT = {
    "intent":        "Are you looking to buy, rent, or sell a property?",
    "budget":        "What budget range are you considering?",   # overridden dynamically
    "location":      "Which city or area are you interested in?",
    "property_type": "What type of property are you looking for? (Condo, House, Villa, Townhouse, Apartment)",
    "timeline":      "When are you planning to move or invest? (Feel free to write anything — next month, 6 months, flexible, etc.)",
}

STEP_ORDER = ["intent", "budget", "location", "property_type", "timeline"]

SORRY_MESSAGES = {
    "intent":        "Sorry, I didn't catch that. Are you looking to **buy**, **rent**, or **sell**?\nPlease use the quick options below or type your answer.",
    "budget":        "Sorry, I couldn't read that budget. Please enter a number with a currency.\n(e.g. **$3,000** · **₹25,000** · **AED 8,000** · **£2,000**)",
    "location":      "Sorry, we don't have listings there yet. Please try another city.\nWe cover Canada, USA, India, UAE, UK, and Australia.",
    "property_type": "Sorry, I didn't recognise that property type.\nWe support: **Condo**, **House**, **Villa**, **Townhouse**, or **Apartment**.",
}

# =========================
# EXTRACTION FUNCTIONS
# =========================

def extract_intent(text):
    t = text.lower()
    if "buy" in t:   return "buy"
    if "rent" in t:  return "rent"
    if "sell" in t:  return "sell"
    return None


def extract_budget(text):
    # Strip "/mo", "/month" so they don't break number parsing
    text = re.sub(r'/(mo|month)', '', text, flags=re.IGNORECASE)
    patterns = [
        (r'AED\s*([\d,\.]+[kKmM]?)',    'AED'),
        (r'AUD\s*([\d,\.]+[kKmM]?)',    'AUD'),
        (r'CAD\s*([\d,\.]+[kKmM]?)',    'CAD'),
        (r'SGD\s*([\d,\.]+[kKmM]?)',    'SGD'),
        (r'£\s*([\d,\.]+[kKmM]?)',      'GBP (£)'),
        (r'€\s*([\d,\.]+[kKmM]?)',      'EUR (€)'),
        (r'₹\s*([\d,\.]+[kKmM]?)',      'INR (₹)'),
        (r'\$\s*([\d,\.]+[kKmM]?)',     'USD ($)'),
        (r'([\d,\.]+[kKmM]?)\s*AED',   'AED'),
        (r'([\d,\.]+[kKmM]?)\s*AUD',   'AUD'),
        (r'([\d,\.]+[kKmM]?)\s*USD',   'USD ($)'),
        (r'([\d,\.]+[kKmM]?)\s*GBP',   'GBP (£)'),
        (r'([\d,\.]+[kKmM]?)\s*EUR',   'EUR (€)'),
        (r'([\d,\.]+[kKmM]?)\s*INR',   'INR (₹)'),
        (r'([\d,\.]+[kKmM]?)\s*CAD',   'CAD'),
        (r'([\d,\.]+[kKmM]?)\s*lakh',  'INR (lakhs)'),
        (r'([\d,\.]+[kKmM]?)\s*crore', 'INR (crores)'),
        (r'([\d,\.]+[kKmM]?)',          'Unknown'),
    ]
    for pattern, currency in patterns:
        m = re.search(pattern, text, re.IGNORECASE)
        if m:
            return m.group(1), currency
    return None, None


def extract_location(text):
    t = text.lower()
    for loc in KNOWN_LOCATIONS:
        if loc in t:
            return loc.title()
    return None


def extract_property_type(text):
    t = text.lower()
    for p in ["condo", "house", "villa", "townhouse", "apartment"]:
        if p in t:
            return p
    return None


# =========================
# BUDGET NORMALIZER
# =========================

def normalize_budget_to_numeric(amount_str, currency_str):
    if not amount_str:
        return None, None
    s = amount_str.replace(",", "").strip()
    multiplier = 1
    if s.lower().endswith("m"):
        multiplier = 1_000_000; s = s[:-1]
    elif s.lower().endswith("k"):
        multiplier = 1_000; s = s[:-1]
    try:
        numeric = float(s) * multiplier
    except ValueError:
        return None, None
    if currency_str and "lakh" in currency_str.lower():
        numeric *= 100_000
    elif currency_str and "crore" in currency_str.lower():
        numeric *= 10_000_000
    code_map = {
        "INR (₹)": "INR", "INR (lakhs)": "INR", "INR (crores)": "INR",
        "USD ($)": "USD", "GBP (£)": "GBP", "EUR (€)": "EUR",
        "AED": "AED", "AUD": "AUD", "CAD": "CAD", "SGD": "SGD",
        "Unknown": None,
    }
    return numeric, code_map.get(currency_str, currency_str)


# =========================
# PROPERTY FILTER
# Picks the right list (sale vs rent) based on intent,
# then filters by location, type, and budget.
# =========================

def filter_properties(lead):
    intent    = (lead.get("intent") or "buy").lower()
    location  = (lead.get("location") or "").strip().lower()
    prop_type = (lead.get("property_type") or "").strip().lower()
    budget_str   = lead.get("budget")
    currency_str = lead.get("budget_currency")

    # Choose the correct pool
    pool = properties_for_rent if intent == "rent" else properties_for_sale

    budget_numeric, budget_currency = normalize_budget_to_numeric(budget_str, currency_str)
    use_budget = bool(budget_numeric and budget_currency and budget_currency != "Unknown")

    def matches(prop, strict_budget):
        if location and location not in prop["location"].lower():
            return False
        if prop_type and prop_type not in prop["type"].lower():
            return False
        if strict_budget and use_budget:
            if prop["price_currency"] != budget_currency:
                return False
            if prop["price_value"] > budget_numeric * 1.2:
                return False
        return True

    results = [p for p in pool if matches(p, strict_budget=True)]
    if not results:
        # Relax budget filter — only location + type
        results = [p for p in pool if matches(p, strict_budget=False)]
    return results, use_budget


# =========================
# HELPERS
# =========================

def check_faq(text):
    t = text.lower()
    for key, val in FAQS.items():
        if key in t:
            return val
    return None


def check_post_qualification_intent(text):
    t = text.lower()
    if any(w in t for w in ["schedule", "visit", "book", "tour", "viewing"]):
        return "visit"
    if any(w in t for w in ["agent", "speak", "call", "contact", "talk"]):
        return "agent"
    if any(w in t for w in ["more", "explore", "other", "another", "options", "listings"]):
        return "more"
    return None


def advance_step():
    lead = st.session_state.lead_data
    for step in STEP_ORDER:
        if lead[step] is None:
            st.session_state.qualification_step = step
            return step
    st.session_state.qualification_step = "done"
    return "done"


def gemini_reply(next_field):
    # Use dynamic budget question based on intent
    q = get_budget_question() if next_field == "budget" else QUESTION_TEXT[next_field]
    conversation = SYSTEM_PROMPT + "\n\n"
    for msg in st.session_state.messages:
        conversation += f"{msg['role']}: {msg['content']}\n"
    conversation += f"\nAssistant should now ask: {q}"
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=conversation
        )
        return response.text.strip()
    except Exception:
        return q


def show_properties():
    st.markdown("---")
    lead = st.session_state.lead_data
    intent = (lead.get("intent") or "buy").lower()
    matched, use_budget = filter_properties(lead)

    # Check if budget was the only thing that caused no strict match
    budget_numeric, budget_currency = normalize_budget_to_numeric(
        lead.get("budget"), lead.get("budget_currency")
    )
    pool = properties_for_rent if intent == "rent" else properties_for_sale
    location  = (lead.get("location") or "").strip().lower()
    prop_type = (lead.get("property_type") or "").strip().lower()

    def strict_ok(prop):
        if location and location not in prop["location"].lower(): return False
        if prop_type and prop_type not in prop["type"].lower():   return False
        if use_budget:
            if prop["price_currency"] != budget_currency:          return False
            if prop["price_value"] > budget_numeric * 1.2:         return False
        return True

    strict_count = sum(1 for p in pool if strict_ok(p))
    budget_relaxed = use_budget and strict_count == 0 and len(matched) > 0

    icon = "🏠" if intent == "rent" else "🏡"
    label = "Rental Properties" if intent == "rent" else "Properties For Sale"

    # ── NO RESULTS AT ALL ──
    if not matched:
        st.markdown(f"## {icon} {label}")
        st.warning(
            f"😔 No {'rentals' if intent=='rent' else 'properties'} found in "
            f"**{lead.get('location', 'your selected area')}** matching your criteria.\n\n"
            "Please try a different search using the buttons below."
        )
        reset_lead()
        return

    st.markdown(f"## {icon} {label} ({len(matched)} found)")

    if budget_relaxed:
        budget_label = "monthly rent" if intent == "rent" else "budget"
        st.info(
            f"⚠️ No exact {budget_label} match found. Showing nearby options — "
            "speak with an agent for tailored listings."
        )

    for i, prop in enumerate(matched):
        with st.container(border=True):
            col_info, col_btn = st.columns([3, 1])
            with col_info:
                st.subheader(prop["title"])
                st.write(f"📍 {prop['location']}")
                # Show label based on intent
                rent_label = "Monthly Rent" if intent == "rent" else "Price"
                st.write(f"💰 {rent_label}: **{prop['price']}**")
                st.write(f"🏠 Type: {prop['type']}")
            with col_btn:
                st.write("")  # spacing
                st.write("")
                # Unique key: index + first 8 chars of title (no spaces)
                safe = prop["title"].replace(" ", "")[:8]
                btn_key = f"sv_{i}_{safe}"
                if st.button("📅 Schedule\nVisit", key=btn_key, use_container_width=True):
                    st.session_state.selected_property = prop["title"]
                    st.session_state.show_agent_form = True
                    st.rerun()


def render_quick_actions():
    st.markdown("### Quick Actions")
    col1, col2 = st.columns(2)
    col3, col4 = st.columns(2)
    quick_input = None
    with col1:
        if st.button("🏡 Buy a Property",   key="qa_buy",   use_container_width=True):
            quick_input = "I want to buy a property"
    with col2:
        if st.button("🏠 Rent a Property",  key="qa_rent",  use_container_width=True):
            quick_input = "I want to rent a property"
    with col3:
        if st.button("💼 Sell a Property",  key="qa_sell",  use_container_width=True):
            quick_input = "I want to sell my property"
    with col4:
        if st.button("📞 Talk to Agent",    key="qa_agent", use_container_width=True):
            st.session_state.selected_property = None
            st.session_state.show_agent_form = True
            st.rerun()
    return quick_input


# =========================
# SELL FLOW HANDLER
# When intent is "sell" qualification completes, we just collect their details
# and connect them to an agent — no property listing to show.
# =========================

def handle_sell_complete():
    st.markdown("---")
    st.markdown("## 💼 Sell Your Property")
    st.info(
        "✅ We've got your details! One of our agents will evaluate your property "
        "and get back to you with the best market value.\n\n"
        "Please fill in the form below to connect with an agent. 👇"
    )
    st.session_state.show_agent_form = True
    st.session_state.selected_property = "Your Property (Sell)"


# =========================
# INITIAL GREETING
# =========================

if not st.session_state.started:
    welcome = "Welcome to our company 👋\n\nGlad to see you here! How can I help you today?"
    st.session_state.messages.append({"role": "assistant", "content": welcome})
    st.session_state.started = True

# =========================
# DISPLAY CHAT HISTORY
# =========================

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Re-render properties / sell form if already done (page rerun)
if st.session_state.qualification_step == "done":
    intent = st.session_state.lead_data.get("intent", "buy")
    if intent == "sell":
        handle_sell_complete()
    else:
        show_properties()

# =========================
# QUICK ACTION BUTTONS
# =========================

quick_input = None
if st.session_state.show_quick_actions:
    quick_input = render_quick_actions()

# =========================
# AGENT CONTACT FORM
# =========================

if st.session_state.show_agent_form:
    prop_name = st.session_state.get("selected_property")
    if prop_name and "Sell" in str(prop_name):
        st.markdown("## 💼 Connect With An Agent to Sell")
    elif prop_name:
        st.markdown(f"## 📅 Schedule Visit — {prop_name}")
    else:
        st.markdown("## 📞 Connect With An Agent")

    with st.form("agent_form"):
        name  = st.text_input("Your Name")
        phone = st.text_input("Phone Number")
        email = st.text_input("Email Address")
        submitted = st.form_submit_button("✅ Submit")
        if submitted and name.strip():
            if prop_name and "Sell" in str(prop_name):
                reply = f"Thanks {name} 👍\n\nAn agent will contact you shortly to evaluate your property."
            elif prop_name:
                reply = f"Thanks {name} 👍\n\nAn agent will arrange your visit to **{prop_name}**."
            else:
                reply = f"Thanks {name} 👍\n\nOne of our agents will contact you shortly."
            st.session_state.messages.append({"role": "assistant", "content": reply})
            st.session_state.show_agent_form = False
            st.session_state.selected_property = None

            # Reset conversation flow after successful submission
            reset_lead()

            # Show quick actions again
            st.session_state.show_quick_actions = True

            st.rerun()
        elif submitted:
            st.warning("Please enter your name to continue.")

# =========================
# USER INPUT
# =========================

user_input = st.chat_input("Type your message...")
if quick_input:
    user_input = quick_input

# =========================
# MAIN FLOW
# =========================

if user_input:

    st.session_state.show_quick_actions = False

    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    step = st.session_state.qualification_step
    assistant_reply = None

    # ── FAQ CHECK ──────────────────────────────────────────────
    faq_response = check_faq(user_input)
    if faq_response:
        assistant_reply = faq_response

    # ── QUALIFICATION IN PROGRESS ──────────────────────────────
    elif step in STEP_ORDER:

        lead = st.session_state.lead_data

        if step == "intent":
            value = extract_intent(user_input)
            if value is None:
                assistant_reply = SORRY_MESSAGES["intent"]
                st.session_state.show_quick_actions = True
            else:
                lead["intent"] = value
                st.session_state.lead_data = lead
                next_step = advance_step()
                # Use dynamic budget question
                if next_step == "budget":
                    assistant_reply = gemini_reply("budget")
                else:
                    assistant_reply = gemini_reply(next_step)

        elif step == "budget":
            amount, currency = extract_budget(user_input)
            if amount is None:
                # Personalise sorry based on intent
                intent_val = lead.get("intent", "buy")
                if intent_val == "rent":
                    assistant_reply = "Sorry, I couldn't read that. Please enter your **monthly rent budget** with a currency.\n(e.g. **₹25,000** · **$3,000** · **AED 8,000** · **£2,000**)"
                else:
                    assistant_reply = SORRY_MESSAGES["budget"]
            else:
                lead["budget"] = amount
                lead["budget_currency"] = currency
                st.session_state.lead_data = lead
                next_step = advance_step()
                assistant_reply = gemini_reply(next_step)

        elif step == "location":
            value = extract_location(user_input)
            if value is None:
                assistant_reply = SORRY_MESSAGES["location"]
            else:
                lead["location"] = value
                st.session_state.lead_data = lead
                next_step = advance_step()
                assistant_reply = gemini_reply(next_step)

        elif step == "property_type":
            value = extract_property_type(user_input)
            if value is None:
                assistant_reply = SORRY_MESSAGES["property_type"]
            else:
                lead["property_type"] = value
                st.session_state.lead_data = lead
                next_step = advance_step()
                assistant_reply = gemini_reply(next_step)

        elif step == "timeline":
            lead["timeline"] = user_input.strip()
            st.session_state.lead_data = lead
            st.session_state.qualification_step = "done"

            intent_val = lead.get("intent", "buy")
            if intent_val == "sell":
                assistant_reply = (
                    "Perfect 👍 I have everything I need.\n\n"
                    "An agent will reach out to evaluate your property and provide the best market offer!"
                )
            elif intent_val == "rent":
                assistant_reply = (
                    "Great 👍 Here are the best rental options matching your requirements!\n\n"
                    "Would you like to:\n- **Schedule a visit**\n- **Speak with an agent**\n- **Explore more options**"
                )
            else:
                assistant_reply = (
                    "Great 👍 Here are the best properties matching your requirements!\n\n"
                    "Would you like to:\n- **Schedule a visit**\n- **Speak with an agent**\n- **Explore more options**"
                )

    # ── POST QUALIFICATION ─────────────────────────────────────
    elif step == "done":
        post = check_post_qualification_intent(user_input)
        intent_val = st.session_state.lead_data.get("intent", "buy")

        if post == "visit":
            assistant_reply = (
                "Great choice! 🏡 Click the **Schedule Visit** button "
                "on any property below, or tell me which one you're interested in."
            )
        elif post == "agent":
            assistant_reply = "Sure! Please fill in the form below and an agent will reach out shortly. 👇"
            st.session_state.show_agent_form = True
        elif post == "more":
            assistant_reply = (
                "Here are all available listings below. "
                "Let me know if you'd like to filter by location or type!"
            )
        else:
            conversation = SYSTEM_PROMPT + "\n\n"
            for msg in st.session_state.messages:
                conversation += f"{msg['role']}: {msg['content']}\n"
            try:
                response = client.models.generate_content(
                    model="gemini-2.5-flash", contents=conversation
                )
                assistant_reply = response.text.strip()
            except Exception:
                assistant_reply = "I'm here to help! Would you like to schedule a visit or speak with an agent?"

    # ── DISPLAY REPLY ──────────────────────────────────────────
    if assistant_reply:
        st.session_state.messages.append({"role": "assistant", "content": assistant_reply})
        with st.chat_message("assistant"):
            st.markdown(assistant_reply)

    # Show properties / sell form once qualification is complete
    if st.session_state.qualification_step == "done":
        intent_val = st.session_state.lead_data.get("intent", "buy")
        if intent_val == "sell":
            handle_sell_complete()
        else:
            show_properties()

    if st.session_state.show_agent_form:
        st.rerun()

# =========================
# SIDEBAR
# =========================

with st.sidebar:
    st.header("📋 Captured Lead")
    lead = st.session_state.lead_data

    def badge(val):
        return str(val) if val else "—"

    intent_val = lead.get("intent") or ""
    budget_label = "Monthly Rent" if intent_val == "rent" else "Budget"

    st.markdown(f"**Intent:** {badge(lead['intent'])}")
    st.markdown(f"**{budget_label}:** {badge(lead['budget'])}")
    st.markdown(f"**Currency / Unit:** {badge(lead['budget_currency'])}")
    st.markdown(f"**Location:** {badge(lead['location'])}")
    st.markdown(f"**Property Type:** {badge(lead['property_type'])}")
    st.markdown(f"**Timeline:** {badge(lead['timeline'])}")

    st.divider()
    st.caption("Raw JSON")
    st.json(lead)
