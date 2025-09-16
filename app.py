import streamlit as st
import os
from groq import Groq
import csv
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("❌ GROQ_API_KEY not found in .env file. Please set it up!")
    st.stop()

client = Groq(api_key=api_key)

# === CORE FUNCTION: Analyze Transcript ===
def analyze_transcript(transcript):
    try:
        # Get Summary (strict 2-sentence limit)
        summary_response = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are a professional summarizer. Summarize the customer service conversation in EXACTLY 2 short, clear sentences. Do not exceed 2 sentences. Focus only on key actions and outcomes."
                },
                {
                    "role": "user",
                    "content": f"Summarize this customer call transcript: {transcript}"
                }
            ],
            model="llama-3.1-8b-instant",  # ✅ Non-deprecated model
            max_tokens=100,
            temperature=0.3
        )

        # Safely extract summary
        if (hasattr(summary_response, 'choices') and 
            len(summary_response.choices) > 0 and
            hasattr(summary_response.choices[0], 'message') and
            hasattr(summary_response.choices[0].message, 'content')):
            summary = summary_response.choices[0].message.content.strip()
        else:
            summary = "Error: Could not extract summary from Groq response."

        # Get Sentiment (strict one word)
        sentiment_response = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert at analyzing customer sentiment. Respond with ONLY ONE WORD: 'Positive', 'Neutral', or 'Negative'."
                },
                {
                    "role": "user",
                    "content": f"Analyze sentiment of this customer transcript: {transcript}"
                }
            ],
            model="llama-3.1-8b-instant",  # ✅ Non-deprecated model
            max_tokens=5,
            temperature=0.1
        )

        # Safely extract sentiment
        if (hasattr(sentiment_response, 'choices') and 
            len(sentiment_response.choices) > 0 and
            hasattr(sentiment_response.choices[0], 'message') and
            hasattr(sentiment_response.choices[0].message, 'content')):
            sentiment = sentiment_response.choices[0].message.content.strip()
        else:
            sentiment = "Error"

        # Clean & standardize sentiment
        if "Positive" in sentiment:
            sentiment = "Positive"
        elif "Negative" in sentiment:
            sentiment = "Negative"
        else:
            sentiment = "Neutral"

        return summary, sentiment

    except Exception as e:
        return f"Groq API Error: {str(e)}", "Error"

# === Save to CSV ===
def save_to_csv(transcript, summary, sentiment, filename="call_analysis.csv"):
    file_exists = os.path.isfile(filename)
    try:
        with open(filename, mode='a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            if not file_exists:
                writer.writerow(["Transcript", "Summary", "Sentiment"])
            writer.writerow([transcript, summary, sentiment])
        return True
    except Exception as e:
        st.error(f"❌ Failed to save CSV: {e}")
        return False

# === STREAMLIT UI ===
st.set_page_config(page_title="📞 Customer Call Analyzer", page_icon="📞")
st.title("📞 Mini Tech Challenge: Customer Call Analyzer")
st.write("Paste a customer service transcript below and click **Analyze** to get a 2-sentence summary + sentiment!")

# Input box
transcript = st.text_area(
    "📝 Paste Customer Transcript Here:",
    height=200,
    placeholder="Customer: Hi, I was trying to book a yoga class...\nAgent: I'm sorry to hear that..."
)

# Analyze button
if st.button("🔍 Analyze Transcript", type="primary"):
    if not transcript.strip():
        st.error("❌ Please enter a transcript!")
    else:
        with st.spinner("🧠 Processing with Groq AI (takes 2-5 sec)..."):
            summary, sentiment = analyze_transcript(transcript)

        # Display results
        st.success("✅ Analysis Complete!")
        
        st.subheader("📄 Original Transcript")
        st.info(transcript)

        st.subheader("📝 AI Summary (2 Sentences Only)")
        st.write(f"**{summary}**")

        st.subheader("😊 Customer Sentiment")
        if sentiment == "Positive":
            st.success(f"🟢 {sentiment}")
        elif sentiment == "Negative":
            st.error(f"🔴 {sentiment}")
        else:
            st.warning(f"🟡 {sentiment}")

        # Save to CSV
        if save_to_csv(transcript, summary, sentiment):
            st.write("💾 Saved to `call_analysis.csv`")

        # Show last 3 rows preview
        st.divider()
        st.caption("📋 Last 3 entries in CSV (preview):")
        try:
            with open("call_analysis.csv", "r", encoding="utf-8") as f:
                lines = f.readlines()[-3:]
                for line in lines:
                    st.caption(f"`{line.strip()}`")
        except:
            st.warning("No data in CSV yet.")

# === DOWNLOAD BUTTON ===
st.divider()
st.subheader("📥 Download Your Analysis CSV")

if os.path.exists("call_analysis.csv"):
    with open("call_analysis.csv", "rb") as file:
        st.download_button(
            label="⬇️ Download call_analysis.csv",
            data=file,
            file_name="call_analysis.csv",
            mime="text/csv",
            type="primary"
        )
else:
    st.info("📁 Analyze a transcript first to create the CSV file.")

# Footer
st.divider()
st.caption("✅ Built for Mini Tech Challenge | Python + Groq API + Streamlit")