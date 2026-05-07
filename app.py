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
2. Budget
3. Location
4. Property type
5. Timeline

HIGH INTENT USERS:
If user asks about:
- availability
- booking
- visit
- pricing
- schedule

Encourage scheduling a visit immediately.

TONE:
Friendly but sales-focused.
"""

# =========================
# SESSION STATE
# =========================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "started" not in st.session_state:
    st.session_state.started = False

if "lead_data" not in st.session_state:
    st.session_state.lead_data = {
        "intent": None,
        "budget": None,
        "location": None,
        "property_type": None,
        "timeline": None
    }

# =========================
# MOCK PROPERTY DATA
# =========================

properties = [
    {
        "title": "Modern Condo Downtown",
        "location": "Toronto",
        "price": "$720,000",
        "type": "Condo"
    },
    {
        "title": "Luxury Family House",
        "location": "Vancouver",
        "price": "$1,200,000",
        "type": "House"
    },
    {
        "title": "Affordable Townhouse",
        "location": "Calgary",
        "price": "$540,000",
        "type": "Townhouse"
    },
    {
        "title": "2 Bedroom Condo",
        "location": "Toronto",
        "price": "$680,000",
        "type": "Condo"
    }
]

# =========================
# FAQ RESPONSES
# =========================

FAQS = {
    "available": "Yes 👍 This property is currently available.\n\nWould you like to schedule a visit?",
    "still on the market": "Yes 👍 It is still available as of now.\n\nWould you like to book a visit?",
    "price negotiable": "In many cases there may be room for negotiation depending on the property.\n\nWould you like to speak with an agent?",
    "documents": "Typically you'll need:\n- ID documents\n- Proof of income\n- Financing details\n\nAn agent can guide you step-by-step.",
    "process to buy": "The process usually includes:\n- Property selection\n- Financing\n- Offer submission\n- Closing\n\nWould you like help finding a property?"
}

# =========================
# FUNCTIONS
# =========================

def check_faq(user_text):
    text = user_text.lower()

    for key, value in FAQS.items():
        if key in text:
            return value

    return None


def extract_budget(text):
    match = re.search(r'(\$?\d+[kKmM]?)', text)

    if match:
        return match.group(1)

    return None


def extract_intent(text):
    text = text.lower()

    if "buy" in text:
        return "buy"

    if "rent" in text:
        return "rent"

    if "sell" in text:
        return "sell"

    return None


def extract_property_type(text):
    text = text.lower()

    property_types = [
        "condo",
        "house",
        "villa",
        "townhouse",
        "apartment"
    ]

    for p in property_types:
        if p in text:
            return p

    return None


def extract_location(text):
    locations = [
        "toronto",
        "vancouver",
        "calgary",
        "new york",
        "los angeles",
        "chicago"
    ]

    text_lower = text.lower()

    for loc in locations:
        if loc in text_lower:
            return loc.title()

    return None


def extract_timeline(text):
    text = text.lower()

    timelines = [
        "immediately",
        "next month",
        "this month",
        "3 months",
        "6 months",
        "weekend"
    ]

    for t in timelines:
        if t in text:
            return t

    return None


def update_lead_data(user_text):

    lead = st.session_state.lead_data

    if not lead["intent"]:
        intent = extract_intent(user_text)
        if intent:
            lead["intent"] = intent

    if not lead["budget"]:
        budget = extract_budget(user_text)
        if budget:
            lead["budget"] = budget

    if not lead["location"]:
        location = extract_location(user_text)
        if location:
            lead["location"] = location

    if not lead["property_type"]:
        property_type = extract_property_type(user_text)
        if property_type:
            lead["property_type"] = property_type

    if not lead["timeline"]:
        timeline = extract_timeline(user_text)
        if timeline:
            lead["timeline"] = timeline

    st.session_state.lead_data = lead


def get_next_question():

    lead = st.session_state.lead_data

    if not lead["intent"]:
        return "Are you looking to buy, rent, or sell a property?"

    if not lead["budget"]:
        return "What budget range are you considering?"

    if not lead["location"]:
        return "Which city or area are you interested in?"

    if not lead["property_type"]:
        return "What type of property are you looking for?"

    if not lead["timeline"]:
        return "When are you planning to move or invest?"

    return None


def show_properties():

    st.markdown("## Matching Properties")

    for property in properties:

        with st.container(border=True):

            st.subheader(property["title"])

            st.write(f"📍 {property['location']}")
            st.write(f"💰 {property['price']}")
            st.write(f"🏠 {property['type']}")

            st.button(
                f"Schedule Visit - {property['title']}",
                key=property["title"]
            )

# =========================
# INITIAL GREETING
# =========================

if not st.session_state.started:

    welcome = """
Welcome to our company 👋

Glad to see you here! Let me know how I can help you today.
"""

    st.session_state.messages.append({
        "role": "assistant",
        "content": welcome
    })

    st.session_state.started = True

# =========================
# DISPLAY CHAT
# =========================

for msg in st.session_state.messages:

    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# =========================
# QUICK ACTION BUTTONS
# =========================

st.markdown("### Quick Actions")

col1, col2 = st.columns(2)
col3, col4 = st.columns(2)

quick_input = None

with col1:
    if st.button("🏡 Buy a Property"):
        quick_input = "I want to buy a property"

with col2:
    if st.button("🏠 Rent a Property"):
        quick_input = "I want to rent a property"

with col3:
    if st.button("💼 Sell a Property"):
        quick_input = "I want to sell my property"

with col4:

    if st.button("📞 Talk to an Agent"):

        st.session_state.show_agent_form = True

# =========================
# AGENT CONTACT FORM
# =========================

if "show_agent_form" not in st.session_state:
    st.session_state.show_agent_form = False

if st.session_state.show_agent_form:

    st.markdown("## 📞 Connect With An Agent")

    with st.form("agent_form"):

        name = st.text_input("Name")

        phone = st.text_input("Phone")

        email = st.text_input("Email")

        submitted = st.form_submit_button("Submit")

        if submitted:

            st.success("Agent request submitted successfully!")

            assistant_reply = f"""
Thanks {name} 👍

One of our agents will contact you shortly.
"""

            st.session_state.messages.append({
                "role": "assistant",
                "content": assistant_reply
            })

            st.session_state.show_agent_form = False

            st.rerun()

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

    # USER MESSAGE

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # FAQ CHECK

    faq_response = check_faq(user_input)

    if faq_response:

        assistant_reply = faq_response

    else:

        # UPDATE LEAD DATA

        update_lead_data(user_input)

        # GET NEXT QUESTION

        next_question = get_next_question()

        # QUALIFICATION COMPLETE

        if next_question is None:

            assistant_reply = """
Great 👍 I found some matching properties for you below.

Would you like to:
- Schedule a visit
- Speak with an agent
- Explore more options
"""

        else:

            # BUILD CONVERSATION

            conversation = SYSTEM_PROMPT + "\n\n"

            for msg in st.session_state.messages:
                conversation += f"{msg['role']}: {msg['content']}\n"

            conversation += f"\nAssistant should ask: {next_question}"

            try:

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=conversation
                )

                assistant_reply = response.text.strip()

            except Exception as e:

                assistant_reply = next_question

    # ASSISTANT MESSAGE

    st.session_state.messages.append({
        "role": "assistant",
        "content": assistant_reply
    })

    with st.chat_message("assistant"):
        st.markdown(assistant_reply)

    # SHOW PROPERTIES IF COMPLETE

    if get_next_question() is None:
        show_properties()

# =========================
# SIDEBAR LEAD DATA
# =========================

with st.sidebar:

    st.header("Captured Lead")

    st.json(st.session_state.lead_data)
