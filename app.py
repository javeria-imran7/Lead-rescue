
import os
import json
import streamlit as st
import streamlit.components.v1 as components

from backend import analyze_chat


# PAGE CONFIGURATION
st.set_page_config(
    page_title="Lead Rescue AI",
    page_icon="🚀",
    layout="wide"
)


# GET API KEY SECURELY
def get_api_key():
    try:
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        return os.getenv("GEMINI_API_KEY")


# COPY BUTTON
def copy_button(message, key):
    safe_message = json.dumps(message)

    html_code = f"""
    <button id="copy_{key}"
    style="
        background:#2563eb;
        color:white;
        border:none;
        padding:9px 18px;
        border-radius:7px;
        cursor:pointer;
        font-size:14px;
    ">
        📋 Copy Follow-up
    </button>

    <script>
    const button = document.getElementById("copy_{key}");
    const text = {safe_message};

    button.addEventListener("click", async function() {{
        try {{
            await navigator.clipboard.writeText(text);
            button.innerText = "Copied!";
        }} catch (error) {{
            button.innerText = "Copy unavailable";
        }}
    }});
    </script>
    """

    components.html(html_code, height=45)


# HEADER
st.title("🚀 Lead Rescue AI")

st.write(
    "Find missed customers and generate "
    "ready-to-send WhatsApp follow-up messages."
)

st.divider()


# SIDEBAR
st.sidebar.header("Business Information")

owner_name = st.sidebar.text_input(
    "Business Owner Name",
    placeholder="Enter owner name"
)

business_context = st.sidebar.text_area(
    "Business Information (Optional)",
    placeholder="Add your business services, prices, timings and policies..."
)


# FILE UPLOAD
st.subheader("📁 Upload WhatsApp Chat")

uploaded_file = st.file_uploader(
    "Upload exported WhatsApp chat (.txt)",
    type=["txt"]
)

st.caption(
    "Use a WhatsApp exported text file. "
    "For the demo, use fictional business chats."
)


# ANALYZE BUTTON
if st.button("🔍 Analyze Chat", type="primary"):

    if uploaded_file is None:
        st.warning("Please upload a WhatsApp chat first.")

    elif not owner_name.strip():
        st.warning("Please enter the business owner name.")

    else:
        try:
            try:
                chat_text = uploaded_file.getvalue().decode("utf-8-sig")
            except UnicodeDecodeError:
                chat_text = uploaded_file.getvalue().decode("utf-16")

            api_key = get_api_key()

            with st.spinner("AI is analyzing the chat..."):

                results = analyze_chat(
                    chat_text=chat_text,
                    business_owner_name=owner_name,
                    business_context=business_context,
                    api_key=api_key
                )

            st.session_state["results"] = results

        except Exception as error:
            st.error(f"Something went wrong: {error}")


# DISPLAY RESULTS
if "results" in st.session_state:

    results = st.session_state["results"]

    st.divider()
    st.subheader("📊 Analysis Results")

    if not results:
        st.success("No missed customers found!")
    else:

        high = sum(r["priority"] == "High" for r in results)
        medium = sum(r["priority"] == "Medium" for r in results)
        low = sum(r["priority"] == "Low" for r in results)

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Leads", len(results))
        col2.metric("High Priority", high)
        col3.metric("Medium Priority", medium)
        col4.metric("Low Priority", low)

        st.divider()

        # SHOW HIGH PRIORITY FIRST
        priority_order = {
            "High": 1,
            "Medium": 2,
            "Low": 3
        }

        sorted_results = sorted(
            results,
            key=lambda x: priority_order[x["priority"]]
        )

        for index, lead in enumerate(sorted_results):

            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:
                    st.subheader(lead["customer_name"])
                    st.write(lead["reason"])

                with col2:
                    priority = lead["priority"]

                    if priority == "High":
                        st.error("🔴 High Priority")
                    elif priority == "Medium":
                        st.warning("🟡 Medium Priority")
                    else:
                        st.success("🟢 Low Priority")

                st.markdown("**Last Customer Message:**")
                st.info(lead["last_customer_message"])

                st.markdown("**Suggested Follow-up:**")
                st.write(lead["follow_up_message"])

                st.caption(
                    f"AI Confidence: "
                    f"{lead['confidence_score'] * 100:.0f}%"
                )

                copy_button(
                    lead["follow_up_message"],
                    index
                )


st.divider()

st.caption(
    "Lead Rescue AI | Review AI-generated messages "
    "before sending them to customers."
)
