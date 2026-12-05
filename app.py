import streamlit as st
from google import genai
import os
client = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"]
)
st.set_page_config(
    page_title="MarketGap AI",
    page_icon="📊",
    layout="wide"
)

st.title("📊 MarketGap AI")
st.subheader("AI-Powered Market Opportunity Discovery Platform")

st.write(
    "Discover customer needs, analyse competitors "
    "and identify potential business opportunities."
)

st.divider()

st.header("Business Profile")

business = st.text_input(
    "Enter your business category",
    placeholder="Example: Bakery"
)

location = st.text_input(
    "Enter your business location",
    placeholder="Example: Hyderabad"
)

customers = st.text_input(
    "Who are your target customers?",
    placeholder="Example: College students"
)

st.header("Market Research")

reviews = st.text_area(
    "Enter customer reviews or feedback",
    placeholder="Example: Customers complain about delayed delivery and high prices."
)

competitors = st.text_area(
    "Enter competitor information",
    placeholder="Example: Competitor A offers fast delivery but has high prices."
)

if st.button("Analyse Market Opportunities", type="primary"):

    if not business.strip() or not reviews.strip():
        st.warning(
            "Please enter business details and customer feedback."
        )

    else:

        st.success("Market research completed!")

        st.divider()

        st.header("📊 Market Analysis Report")

        st.subheader("1. Business Overview")

        st.write("**Business Category:**", business)
        st.write("**Location:**", location or "Not specified")
        st.write("**Target Customers:**", customers or "Not specified")

        st.divider()

        st.subheader("2. Customer Needs Analysis")

        feedback = reviews.lower()

        issues = {
            "Delivery Problems": [
                "delayed delivery", "late delivery",
                "slow delivery", "delivery delay"
            ],
            "High Pricing": [
                "expensive", "high price",
                "costly", "unaffordable"
            ],
            "Poor Customer Support": [
                "poor customer support", "bad service",
                "no response", "customer service"
            ],
            "Product Quality": [
                "poor quality", "bad quality",
                "damaged", "defective"
            ],
            "Limited Variety": [
                "limited variety", "less variety",
                "no options", "limited choices"
            ],
            "Availability Problems": [
                "out of stock", "unavailable",
                "not available"
            ]
        }

        detected = []

        for issue, keywords in issues.items():
            if any(word in feedback for word in keywords):
                detected.append(issue)

        if detected:
            for issue in detected:
                st.write("🔴", issue)
        else:
            st.info(
                "No specific customer problem was detected. "
                "More detailed feedback is required."
            )

        st.divider()

        st.subheader("3. Competitor Analysis")

        if competitors.strip():

            st.write("**Competitor Information Provided:**")
            st.write(competitors)

            competitor_text = competitors.lower()

            if any(word in competitor_text for word in
                   ["expensive", "high price", "costly"]):
                st.write(
                    "💡 Possible gap: Affordable pricing."
                )

            if any(word in competitor_text for word in
                   ["slow delivery", "delayed delivery"]):
                st.write(
                    "💡 Possible gap: Faster delivery."
                )

            if any(word in competitor_text for word in
                   ["poor service", "bad service"]):
                st.write(
                    "💡 Possible gap: Better customer service."
                )

        else:
            st.info("Competitor information was not provided.")

        st.divider()

        st.subheader("4. Identified Market Opportunities")

        opportunities = {
            "Delivery Problems":
                "Introduce faster and more reliable delivery.",
            "High Pricing":
                "Offer affordable products and competitive pricing.",
            "Poor Customer Support":
                "Provide responsive customer support.",
            "Product Quality":
                "Focus on better product quality and quality control.",
            "Limited Variety":
                "Introduce more product choices and varieties.",
            "Availability Problems":
                "Maintain sufficient stock and product availability."
        }

        if detected:
            for issue in detected:
                st.write("✅", opportunities[issue])
        else:
            st.write(
                "Collect more customer feedback to identify "
                "potential market opportunities."
            )

        st.divider()

        st.subheader("5. Business Recommendations")

        st.write(
            f"1. Understand the needs of your target customers."
        )

        st.write(
            f"2. Study competitors in the {business} market."
        )

        st.write(
            "3. Focus on solving the customer problems identified above."
        )

        st.write(
            "4. Develop a competitive pricing and marketing strategy."
        )

        st.write(
            "5. Regularly collect customer feedback to improve the business."
        )
        st.divider()
    st.success("Market Analysis Report Generated Successfully!")

    st.divider()
    st.subheader("4. Gemini AI Strategic Market Analysis")
    with st.spinner("Generating deeper AI insights with Gemini..."):
        try:
            prompt = f"""
            Act as a business strategy expert. Analyze the following business details and identify market gaps and opportunities:
            - Business Category: {business}
            - Location: {location or "Not specified"}
            - Target Customers: {customers or "Not specified"}
            - Customer Reviews/Feedback: {reviews}
            - Competitor Information: {competitors or "Not specified"}
            
            Provide:
            1. Key Customer Pain Points
            2. Competitor Weaknesses
            3. Top 3 Actionable Market Opportunities
            """
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )
            st.markdown(response.text)
        except Exception as e:
            st.error(f"AI Analysis Error: {e}")
        st.divider()
        st.caption("MarketGap AI | AI Fellowship Project")
