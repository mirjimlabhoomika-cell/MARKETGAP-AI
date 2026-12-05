import streamlit as st
import pandas as pd
import io
import json

try:
    from google import genai
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False

try:
    from gtts import gTTS
    HAS_GTTS = True
except ImportError:
    HAS_GTTS = False

st.set_page_config(page_title="MarketGap AI", page_icon="📊", layout="wide")

PRESETS = {
    "Custom Input (Enter or Speak Your Own Idea)": {
        "business": "",
        "location": "",
        "customers": "",
        "reviews": "",
        "competitors": ""
    },
    "Scenario 1: Homemade Millet Snacks & Healthy Tiffin": {
        "business": "Homemade Millet Snacks & Healthy Tiffin",
        "location": "Madhapur & Gachibowli, Hyderabad",
        "customers": "Working professionals and health-conscious families",
        "reviews": (
            "Most tiffin services use too much oil and heavy masala.\n"
            "Delivery is always late by 45 minutes during lunch hours.\n"
            "No sugar-free or diabetic-friendly millet snack options available.\n"
            "Packaging leaks often and feels unhygienic.\n"
            "Prices are high for small portion sizes."
        ),
        "competitors": (
            "Competitor A (Local Curry Point): Cheap pricing (Rs 90), but very oily food and no delivery.\n"
            "Competitor B (Cloud Kitchen): Good app ordering, but expensive (Rs 220) and slow delivery.\n"
            "Competitor C (Home Chef): Hygienic food, but limited variety and out of stock early."
        )
    },
    "Scenario 2: Eggless Custom Home Bakery": {
        "business": "Eggless Custom Home Bakery",
        "location": "Secunderabad, Telangana",
        "customers": "Parents ordering birthday cakes and festive hampers",
        "reviews": (
            "Commercial bakeries use too much artificial cream and sugar.\n"
            "Hard to find fresh eggless millet or whole-wheat cakes on short notice.\n"
            "Delivery charges are too expensive for nearby areas.\n"
            "No response on WhatsApp when asking for custom designs."
        ),
        "competitors": (
            "Competitor A (Chain Bakery): Fast availability, but generic designs and heavy cream.\n"
            "Competitor B (Instagram Baker): Great designs, but very costly and poor customer support."
        )
    },
    "Scenario 3: Tailoring, Blouse Stitching & Alteration Studio": {
        "business": "Doorstep Ladies Tailoring & Custom Blouse Studio",
        "location": "Ameerpet & Kukatpally, Hyderabad",
        "customers": "Working women and brides needing timely, well-fitted outfits",
        "reviews": (
            "Local tailors always delay delivery past the promised function date.\n"
            "Fittings are loose and require 2 to 3 repeat visits.\n"
            "No doorstep pickup or WhatsApp updates on stitching progress."
        ),
        "competitors": (
            "Competitor A (Boutique): Good finishing, but very expensive and slow.\n"
            "Competitor B (Street Tailor): Affordable, but delayed delivery and poor communication."
        )
    }
}
LANG_OPTIONS = {
    "English (India)": {"code": "en", "tld": "co.in"},
    "Telugu (తెలుగు)": {"code": "te", "tld": "com"},
    "Hindi (हिंदी)": {"code": "hi", "tld": "co.in"}
}

def make_audio(text_to_speak: str, lang_label: str):
    if not HAS_GTTS or not text_to_speak.strip():
        return None
    cfg = LANG_OPTIONS.get(lang_label, {"code": "en", "tld": "co.in"})
    try:
        tts = gTTS(text=text_to_speak, lang=cfg["code"], tld=cfg["tld"])
        fp = io.BytesIO()
        tts.write_to_fp(fp)
        fp.seek(0)
        return fp
    except Exception:
        return None

def translate_for_voice(text_en: str, lang_label: str) -> str:
    if lang_label == "English (India)":
        return text_en
    api_key = st.secrets.get("GEMINI_API_KEY", None) if hasattr(st, "secrets") else None
    if HAS_GENAI and api_key:
        try:
            client = genai.Client(api_key=api_key)
            target = "Telugu" if "Telugu" in lang_label else "Hindi"
            res = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=f"Translate this business summary into simple, warm spoken {target} so a home-based woman entrepreneur can easily understand it. Return only the translation:\n\n{text_en}"
            )
            return res.text.strip()
        except Exception:
            pass
    if "Telugu" in lang_label:
        return f"మీ వ్యాపార అవకాశం నివేదిక సిద్ధంగా ఉంది. {text_en}"
    return f"आपकी व्यवसाय अवसर रिपोर्ट तैयार है। {text_en}"

def ask_voice_copilot(question: str, context: dict, lang_label: str) -> str:
    biz = str(context.get("business", "your venture"))
    loc = str(context.get("location", "your area"))
    cust = str(context.get("customers", "your customers"))
    score = context.get("score", 75)
    issues = context.get("issues", [])

    top_issue = "service quality"
    top_opp = "start with a small trial offer"
    if issues and isinstance(issues, list) and len(issues) > 0:
        first = issues[0]
        if isinstance(first, (list, tuple)) and len(first) >= 3:
            top_issue = str(first[0])
            if isinstance(first[2], dict):
                top_opp = str(first[2].get("opportunity", top_opp))

    api_key = None
    try:
        if "GEMINI_API_KEY" in st.secrets:
            api_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        api_key = None

    if HAS_GENAI and api_key:
        try:
            client = genai.Client(api_key=api_key)
            prompt = (
                f"You are MarketGap AI's friendly Voice Business Guide helping a woman entrepreneur or community problem-solver in India. "
                f"Respond in {lang_label} using simple, encouraging everyday words (under 110 words). "
                f"Idea: {biz} in {loc} helping {cust}. Opportunity Score: {score}/100. "
                f"Main Problem: {top_issue}. Best Solution: {top_opp}. "
                f"User Question: {question}"
            )
            response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
            if response and response.text:
                return response.text
        except Exception:
            pass

    q = str(question).lower()
    if any(w in q for w in ["price", "pricing", "cost", "charge", "rupee"]):
        ans = (
            f"Simple Pricing Plan for {biz} in {loc}: "
            f"Start with a small Trial Pack at Rs 149 to Rs 199 so new customers can test your quality without hesitation. "
            f"Once they love it, offer a Weekly Pack at Rs 799 to Rs 999 for steady income."
        )
    elif any(w in q for w in ["whatsapp", "message", "marketing", "promote", "caption", "post"]):
        ans = (
            f"Ready-to-Send WhatsApp Message: "
            f"Hello! Tired of {top_issue.lower()}? At {biz} in {loc}, we make fresh, reliable solutions specially for {cust}. "
            f"Try our starter offer this week! Reply YES to see today's options."
        )
    elif any(w in q for w in ["risk", "challenge", "problem", "fail", "careful", "mistake"]):
        ans = (
            f"Two Mistakes to Avoid in {loc}: "
            f"First, do not spend money on bulk packaging before 10 to 15 real people buy your trial offer. "
            f"Second, serve a 3 to 5 kilometer area near your home really well before expanding."
        )
    else:
        ans = (
            f"Your Opportunity Score for {biz} is {score} out of 100. "
            f"Your strongest advantage is fixing {top_issue}. "
            f"Next Step: {top_opp} Test this with 10 local customers in {loc} this week."
        )
    return translate_for_voice(ans, lang_label)
if "report_context" not in st.session_state:
    st.session_state.report_context = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "voice_notes" not in st.session_state:
    st.session_state.voice_notes = ""
with st.sidebar:
    st.header("🗣️ Voice & Language Access")
    voice_lang = st.selectbox("Choose Listening & Assistant Language:", list(LANG_OPTIONS.keys()))
    st.caption("Designed for accessibility: listen to your entire report and AI guidance in English, Telugu, or Hindi.")

    st.divider()
    st.header("⚡ Real-World Problem Presets")
    selected_preset = st.selectbox("Try a sample market problem:", list(PRESETS.keys()))

    st.divider()
    st.header("📂 Upload Saved Report")
    uploaded_file = st.file_uploader("Re-open a previously downloaded MarketGap report (.json or .txt)", type=["json", "txt"])
    if uploaded_file is not None:
        raw_bytes = uploaded_file.read().decode("utf-8", errors="ignore")
        if uploaded_file.name.endswith(".json"):
            try:
                loaded_data = json.loads(raw_bytes)
                st.session_state.report_context = loaded_data
                st.success("✅ Saved report loaded! Scroll down to view or listen.")
            except Exception:
                st.error("Could not read JSON report file.")
        else:
            st.session_state.report_context = {
                "business": uploaded_file.name.replace(".txt", ""),
                "location": "Uploaded Report",
                "customers": "Community Customers",
                "score": 80,
                "issues": [("Uploaded Customer Feedback", 1, {"opportunity": "Review your uploaded notes and test with 10 local customers.", "validation": "Share your starter offer on WhatsApp today."})],
                "competitors": "",
                "raw_uploaded_text": raw_bytes
            }
            st.success("✅ Text report uploaded! Ask the AI Voice Assistant about it below.")

    st.divider()
    st.header("🛡️ Responsible AI & Ethics")
    st.info(
        "**Inclusive & Ethical Design:**\n"
        "- Built for every woman entrepreneur & problem-solver—including voice-first support for non-readers.\n"
        "- Uses only your own inputs (no private data scraping).\n"
        "- Validate every idea with 10-15 real people before investing."
    )

preset_data = PRESETS[selected_preset]

st.title("📊 MarketGap AI")
st.markdown("#### *\"Every Problem Holds a Possibility — Turning Everyday Voices into Real Ventures.\"*")
st.write("An inclusive, voice-enabled opportunity discovery platform empowering women entrepreneurs and everyday problem-solvers to turn customer frustrations into validated businesses.")
st.divider()

with st.expander("🎙️ Speak Your Idea or Customer Feedback (Voice-First Accessibility)", expanded=False):
    st.write("Cannot type or prefer speaking? Record your business idea and customer problems in your own voice:")
    audio_note = st.audio_input("Tap the microphone to record your voice note")
    if audio_note is not None:
        st.audio(audio_note)
        api_key = st.secrets.get("GEMINI_API_KEY", None) if hasattr(st, "secrets") else None
        if HAS_GENAI and api_key:
            if st.button("✨ Convert My Voice Into Business Inputs"):
                try:
                    client = genai.Client(api_key=api_key)
                    audio_bytes = audio_note.read()
                    res = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=[
                            "Transcribe and summarize this founder's voice note into clear customer complaints and business goals in English:",
                            genai.types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav")
                        ]
                    )
                    st.session_state.voice_notes = res.text
                    st.success("✅ Voice transcribed! Added to your feedback box below.")
                except Exception as e:
                    st.warning(f"Voice transcription unavailable right now: {e}")
        else:
            st.info("🎙️ Voice recorded! Add your GEMINI_API_KEY in Streamlit Secrets for automatic speech-to-text, or type key points below.")
            st.header("Step 1: Define the Problem & People You Want to Help")
col1, col2, col3 = st.columns(3)
with col1:
    business = st.text_input("Your Idea or Business Category", value=preset_data["business"], placeholder="e.g., Eggless Home Bakery")
with col2:
    location = st.text_input("City / Neighborhood", value=preset_data["location"], placeholder="e.g., Kukatpally, Hyderabad")
with col3:
    customers = st.text_input("Who Faces This Problem?", value=preset_data["customers"], placeholder="e.g., Working parents or seniors")

st.header("Step 2 & 3: Real Customer Frustrations & Existing Alternatives")
default_reviews = st.session_state.voice_notes if st.session_state.voice_notes else preset_data["reviews"]
col_left, col_right = st.columns(2)
with col_left:
    reviews = st.text_area("Paste or Speak Customer Reviews, Complaints, or Survey Replies", value=default_reviews, height=170)
with col_right:
    competitors = st.text_area("List 2-4 Existing Alternatives (Strengths & Weaknesses)", value=preset_data["competitors"], height=170)

with st.expander("⚙️ Step 4 Calibration: Adjust Your Priorities (Optional)"):
    w_col1, w_col2, w_col3 = st.columns(3)
    with w_col1:
        weight_pain = st.slider("How Urgent Is the Customer Problem?", 1, 10, 8)
    with w_col2:
        weight_gap = st.slider("How Weak Are Current Alternatives?", 1, 10, 7)
    with w_col3:
        weight_cost = st.slider("Can You Start With Low Budget?", 1, 10, 9)

if st.button("🚀 Discover Market Opportunities", type="primary", use_container_width=True):
    if not business.strip() or not reviews.strip():
        st.warning("Please enter your idea/category and at least a few lines of customer feedback.")
    else:
        feedback = reviews.lower()
        issue_catalog = {
            "Delivery & Punctuality Gaps": {
                "keywords": ["delayed", "late", "slow", "delivery", "time", "45 minutes", "cancel", "function date"],
                "opportunity": "Promise fixed-time local delivery or punctual arrival slots people can rely on.",
                "validation": "Test a 5-day on-time guarantee with 10 nearby customers."
            },
            "Pricing & Transparency Mismatch": {
                "keywords": ["expensive", "high price", "costly", "unaffordable", "prices are high", "small portion", "hidden charges"],
                "opportunity": "Offer clear, upfront pricing with small starter packs or weekly value plans.",
                "validation": "Share a Rs 199 starter offer on WhatsApp to see how many people order."
            },
            "Health, Hygiene & Trust": {
                "keywords": ["oil", "oily", "masala", "artificial", "sugar", "hygiene", "unhygienic", "leaks", "poor quality", "damaged", "verified"],
                "opportunity": "Stand out with clean, safe, transparent preparation and verified service quality.",
                "validation": "Share a short behind-the-scenes video showing your hygiene and quality standards."
            },
            "Variety & Personalization": {
                "keywords": ["limited variety", "less variety", "no options", "no sugar-free", "diabetic", "millet", "short notice", "custom", "fittings", "loose"],
                "opportunity": "Create tailored, custom-fit options (such as sugar-free, millet-based, or custom-made solutions).",
                "validation": "Run a quick 3-option WhatsApp or Instagram poll to see what people want most."
            },
            "Communication & Availability": {
                "keywords": ["no response", "whatsapp", "support", "service", "out of stock", "unavailable", "communication", "updates", "pickup"],
                "opportunity": "Provide fast WhatsApp replies, doorstep pickup, and clear order updates.",
                "validation": "Follow up with 15 local inquiries using a simple, friendly WhatsApp catalog."
            }
        }

        detected_issues = []
        for category, details in issue_catalog.items():
            matches = sum(1 for kw in details["keywords"] if kw in feedback)
            if matches > 0:
                detected_issues.append((category, matches, details))

        detected_issues.sort(key=lambda x: x[1], reverse=True)
        base_score = min(len(detected_issues) * 14, 55)
        comp_bonus = 15 if competitors.strip() else 5
        hitl_bonus = int(((weight_pain + weight_gap + weight_cost) / 30) * 30)
        opportunity_score = min(base_score + comp_bonus + hitl_bonus, 96)

        st.session_state.report_context = {
            "business": business,
            "location": location or "Local Community",
            "customers": customers or "Everyday Customers",
            "score": opportunity_score,
            "issues": detected_issues,
            "competitors": competitors
        }
        welcome_msg = translate_for_voice(
            f"Hello! I have read your {business} opportunity report. Your Opportunity Score is {opportunity_score} out of 100. Ask me anything or tap a button below to hear advice.",
            voice_lang
        )
        st.session_state.chat_history = [{"role": "assistant", "content": welcome_msg}]

if st.session_state.report_context:
    ctx = st.session_state.report_context
    detected_issues = ctx["issues"]

    st.success("✅ Market Opportunity Analysis Complete!")
    st.divider()

    st.header("📊 Opportunity & Solution Dashboard")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Opportunity Score", f"{ctx['score']} / 100", "Strong Opportunity" if ctx["score"] >= 70 else "Promising")
    m2.metric("Customer Problems Found", len(detected_issues))
    m3.metric("Focus Area", ctx["location"].split(",")[0])
    m4.metric("Recommended Start", "Small Local Pilot")

    top_pain_summary = ", ".join([i[0] for i in detected_issues[:2]]) if detected_issues else "general service improvements"
    top_action_summary = detected_issues[0][2]["opportunity"] if detected_issues else "talk to 10 local customers first"
    spoken_summary_en = (
        f"MarketGap AI Summary for {ctx['business']} in {ctx['location']}. "
        f"Your Opportunity Score is {ctx['score']} out of 100. "
        f"The main customer frustrations found are {top_pain_summary}. "
        f"Your best solution angle is to {top_action_summary}"
    )
    localized_summary = translate_for_voice(spoken_summary_en, voice_lang)

    with st.expander(f"🔊 Listen to Full Audio Summary in {voice_lang} (For All Founders & Non-Readers)", expanded=True):
        st.write(f"*{localized_summary}*")
        if HAS_GTTS:
            if st.button(f"▶️ Read Report Aloud in {voice_lang}"):
                audio_fp = make_audio(localized_summary, voice_lang)
                if audio_fp:
                    st.audio(audio_fp, format="audio/mp3")
                else:
                    st.warning("Audio generation requires an active internet connection.")
        else:
            st.caption("Tip: Run python -m pip install gTTS to enable voice playback.")

    st.subheader("1. Top Customer Frustrations (Voice of the Customer)")
    if detected_issues:
        chart_df = pd.DataFrame({
            "Customer Problem": [item[0] for item in detected_issues],
            "Mentions in Feedback": [item[1] for item in detected_issues]
        })
        st.bar_chart(chart_df.set_index("Customer Problem"))

    st.subheader("2. Market Gap & Solution Matrix")
    if detected_issues:
        matrix_rows = []
        for category, _, details in detected_issues:
            comp_status = "❌ Unsolved by Existing Options" if ctx["competitors"].strip() else "⚠️ Check Locally"
            matrix_rows.append({
                "Unmet Customer Need": category,
                "Current Market Status": comp_status,
                "Your Winning Solution": details["opportunity"]
            })
        st.table(pd.DataFrame(matrix_rows))

    st.subheader("3. Simple 7-Day Real-World Validation Plan")
    if detected_issues:
        for idx, (category, _, details) in enumerate(detected_issues[:3], start=1):
            st.markdown(f"**Step {idx} ({category}):** {details['validation']}")

    st.subheader("4. Save or Share Your Report")
    dl_col1, dl_col2 = st.columns(2)
    report_text = (
        f"MARKETGAP AI - OPPORTUNITY & SOLUTION BRIEF\n"
        f"Slogan: Every Problem Holds a Possibility\n\n"
        f"Idea: {ctx['business']} | Area: {ctx['location']} | People Helped: {ctx['customers']}\n"
        f"Opportunity Score: {ctx['score']}/100\n\n"
        f"SUMMARY ({voice_lang}):\n{localized_summary}\n\n"
        f"RECOMMENDED SOLUTIONS:\n" +
        "\n".join([f"- {c}: {d['opportunity']}" for c, _, d in detected_issues])
    )
    with dl_col1:
        st.download_button("📥 Download Readable Action Plan (.txt)", data=report_text, file_name="marketgap_action_plan.txt", mime="text/plain", use_container_width=True)
    with dl_col2:
        st.download_button("💾 Save Project File to Re-Upload Later (.json)", data=json.dumps(ctx, indent=2), file_name="marketgap_saved_project.json", mime="application/json", use_container_width=True)

    st.divider()

    st.header(f"🎙️ AI Voice & Business Assistant ({voice_lang})")
    st.caption("Ask a question by typing or tapping a button—the assistant answers in text AND voice!")

    q_col1, q_col2, q_col3 = st.columns(3)
    quick_prompt = None
    if q_col1.button("💰 How should I price my starter offer?"):
        quick_prompt = "How should I price my starter offer?"
    if q_col2.button("📲 Write a WhatsApp launch message"):
        quick_prompt = "Write a WhatsApp launch message"
    if q_col3.button("⚠️ What mistakes should I avoid?"):
        quick_prompt = "What mistakes should I avoid?"

    for idx, msg in enumerate(st.session_state.chat_history):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and HAS_GTTS:
                if st.button("🔊 Listen to Answer", key=f"hist_tts_{idx}_{len(st.session_state.chat_history)}"):
                    msg_audio = make_audio(msg["content"], voice_lang)
                    if msg_audio:
                        st.audio(msg_audio, format="audio/mp3")

    user_question = st.chat_input("Ask the AI Voice Assistant about pricing, WhatsApp outreach, or next steps...")
    active_query = quick_prompt or user_question

    if active_query:
        st.session_state.chat_history.append({"role": "user", "content": active_query})
        with st.chat_message("user"):
            st.markdown(active_query)
        reply = ask_voice_copilot(active_query, ctx, voice_lang)
        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.markdown(reply)
            if HAS_GTTS:
                reply_audio = make_audio(reply, voice_lang)
                if reply_audio:
                    st.audio(reply_audio, format="audio/mp3")

st.divider()
st.caption("MarketGap AI | Every Problem Holds a Possibility — Empowering Women Entrepreneurs & Everyday Problem-Solvers")
