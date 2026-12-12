# ==============================================================================
# 0. REQUIRED LIBRARIES & DEPENDENCIES
# ==============================================================================
# Standard library utilities for regex and in-memory buffer handling
import re
import io

# Data manipulation, visualization, and core web framework
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

# LangChain Pandas agent, Google Gemini chat model, callbacks, and memory
from langchain_experimental.agents.agent_toolkits import create_pandas_dataframe_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.callbacks.streamlit import StreamlitCallbackHandler
from langchain_classic.memory import ConversationBufferMemory

# Custom utility functions from local module
from function import (
    init_state,
    reset_conversation,
    reset_state,
    change_on_api_key,
    read_files,
    change_on_lan
)


# ==============================================================================
# 1. SESSION STATE & PAGE CONFIGURATION
# ==============================================================================
# Initialize required session state variables before rendering UI components
init_state()

# Configure browser tab metadata and centered layout
st.set_page_config(
    page_title="InsightData: AI Analyst",
    page_icon="📊",
    layout="centered"
)

# Render main application header and introductory instructions
st.title("📊 InsightData: AI-Powered Analyst")

st.markdown("""
Welcome to **InsightData**! 🚀  
Upload your **CSV** or **Excel** files and ask questions in plain English.  
This agent can analyze your data, calculate metrics, and even generate **Python code** to visualize trends.

**Supported Formats:** `.csv`, `.xlsx`
""")


# ==============================================================================
# 2. SIDEBAR SETTINGS, DATA SOURCE & DOCUMENTATION
# ==============================================================================
with st.sidebar:
    # --- Global Settings ---
    st.header("⚙️ App Settings")

    # Securely capture the Google Gemini API key and trigger reset on change
    st.text_input(
        "🔑 Gemini API Key",
        type="password",
        on_change=change_on_api_key,
        key="google_api_key",
        help="Paste your Google Gemini API Key here. This is required to power the AI analyst."
    )

    # Language selector that rebuilds the agent with the chosen output language
    chosen_language = st.selectbox(
        "🗣️ AI Response Language", 
        ["English", "Indonesian"],
        index=0,
        on_change=change_on_lan,
        help="Choose the language for the analysis results. Changing this will reboot the AI agent with the new language persona."
    )

    st.divider()

    # --- Session Management Controls ---
    st.subheader("🛠️ Session Controls")

    # Soft reset: clear chat history while retaining loaded DataFrames
    st.button(
        "🧹 Clear Conversation",
        on_click=reset_conversation,
        use_container_width=True,
        help="Wipe the chat history to start a fresh topic (Data remains loaded)."
    )

    # Hard reset: wipe uploaded files, chat history, and AI memory while keeping the API key
    st.button(
        "🔴 Hard Reset System",
        type="primary",
        on_click=reset_state,
        use_container_width=True,
        help="Resets uploaded files, chat history, and AI memory. Your API Key remains active."
    )

    st.divider()

    # --- Data Source Selection ---
    st.subheader("📊 Data Source")

    tab_upload, tab_url = st.tabs(["📂 Upload File", "🔗 Cloud / URL"])
    
    with tab_upload:
        uploaded_files = st.file_uploader(
            "Drop files here",
            type=["csv", "xlsx"],
            accept_multiple_files=True,
            help="Supported formats: .csv and .xlsx"
        )

    with tab_url:
        uploaded_link = st.text_input(
            "Paste Data URL",
            placeholder="e.g., https://docs.google.com/...",
            help="Enter a direct link to a CSV or a public Google Sheet URL."
        )

    # Immediate status feedback for detected files or URLs
    if uploaded_files:
        st.success(f"📂 {len(uploaded_files)} file(s) ready to process!", icon="✅")
    elif uploaded_link:
        if re.search(r"/d/([a-zA-Z0-9-_]+)", uploaded_link):
            st.success("🔗 Valid Google Sheets URL detected!", icon="✅")
        elif uploaded_link.endswith(".csv"):
            st.success("🌐 Valid Direct CSV Link detected!", icon="✅")
        else:
            st.warning("🔗 Invalid URL format. Please ensure it contains '/d/SHEET_ID'", icon="⚠️")
    else:
        st.info("👈 Waiting for data...", icon="ℹ️")

    # Trigger button to ingest data and initialize the Pandas agent
    upload_btn = st.button(
        "⚡ Initialize & Analyze",
        use_container_width=True,
        disabled=not (uploaded_files or uploaded_link),
        help="Process the data and wake up the AI Agent."
    )

    st.divider()

    # --- Help & Documentation ---
    st.subheader("ℹ️ Help & Guidelines")

    # Data quality requirements and auto-cleaning rules
    with st.expander("⚠️ Data Quality & Format Guide"):
        st.markdown("""
        **1. 🤖 System Auto-Cleaning**
        To prevent crashes, we automatically perform these actions on upload:
        - **Ghost Rows/Cols:** Removes rows/columns that are 100% empty.
        - **Deduplication:** Removes identical duplicate rows.

        **2. 🫵 Critical User Requirements (MUST READ)**
        To ensure the AI understands your data, your file **MUST** follow these rules:
        
        - **🚫 No Merged Cells:** Unmerge all cells. Merged headers confuse the AI.
        - **📝 Single-Row Header:** The first row must be the header. Avoid complex multi-level headers (e.g., 'Sales' -> 'Q1', 'Q2' stacked).
        - **🔢 Consistent Data Types:** Do not mix text and numbers in one column. 
          - *Good:* `1000`, `2500`
          - *Bad:* `1,000` (string), `2k` (string), `USD 500` (string).
        - **📅 Standard Date Formats:** Use standard formats like `YYYY-MM-DD` or `DD/MM/YYYY`.
        
        > **⚠️ Note:** "Garbage In, Garbage Out."  
        If the data structure is messy (e.g., heavily formatted reports meant for printing), the AI analysis will likely fail or be inaccurate.
        """)

    # Source priority rules between local files and cloud URLs
    with st.expander("🔌 Data Source Priority (File vs URL)"):
        st.markdown("""
        **1. 🥇 Priority: Local Files**
        The system prioritizes **Uploaded Files** above all else. 
        - If you have both a file in the uploader AND a URL in the text box, the Agent will **IGNORE the URL** and only analyze the file.
        
        **2. 🚫 No Merging**
        Currently, the system does **not** combine data from different sources. 
        - It is strictly **One Source at a Time** (Either Local Files OR Cloud URL).
        
        **3. 🔄 How to Switch to URL**
        If you want to analyze a Google Sheet URL, you must first **remove all uploaded files** (click the 'X' on the file widget) to force the system to look at the link.
        """)

    # Step-by-step usage guide
    with st.expander("📚 How To Use"):
        st.markdown("""
        **1. 🔑 API Configuration**  
        Enter your **Google Gemini API Key** in the sidebar first. This is required to power the AI engine.
        
        **2. 🌐 Select Language**  
        Choose your preferred response language (**English** or **Indonesian**). 
        
        **3. 📂 Load Data**  
        Upload a **.csv / .xlsx** file OR paste a **Google Sheet URL**. 
        Then, click **'⚡ Initialize & Analyze'** to wake up the AI Agent.
        
        **4. 💬 Start Querying**
        Once connected, type your questions naturally in the chat (e.g., *"What is the total sales trend?"*).
        
        ---
        **💡 Pro Tip:**
        *Want to switch languages mid-conversation?* **Just change it in the sidebar!** The agent will automatically update its settings and answer your next question in the new language. No need to reconnect.
        """)

    # Frequently Asked Questions
    with st.expander("❓ FAQ (Frequently Asked Questions)"):
        st.markdown("""
        **Q: Can this agent modify or delete my original files?**  
        A: **No.** When you upload a file, your browser sends a **copy** of it to the app. The app and the AI only work on that copy, which is kept in memory. Even if the AI removes rows, changes values, or deletes something, it only changes the copy, and the copy disappears when you refresh the page or reset the session. The original file on your computer is never changed. A Google Sheet is also safe: the app only reads it. To be extra safe, when you share the sheet, set "Anyone with the link" to **Viewer** (view only) and not Editor, so nobody who has the link can edit your sheet.

        **Q: Does the AI run code on my data? Is that safe?**  
        A: **Yes.** To answer a question, the agent writes Python code and runs it on the loaded data. This is how it calculates numbers and draws charts. The code runs on the machine that hosts this app, and it is not isolated. It is safe enough for data you trust, but there are two reasons not to use data you do not trust:
        - **Safety:** the AI decides what code to write by reading your question and your data. If a file or sheet contains text meant to trick the AI (for example, a cell that says "ignore your instructions and do something else"), the AI might follow it and run code you did not ask for.
        - **Accuracy:** the AI works with whatever the data says. If the data is wrong or messy, the results will be wrong too.

        **Q: Is it safe/bad to upload "dirty" or uncleaned data?**  
        A: **It is not dangerous, but it reduces accuracy.** 
        - **System Safety:** We automatically remove completely empty rows/columns and duplicates to prevent system crashes.  
        - **Analysis Accuracy:** However, if a column has mixed formats (e.g., a 'Price' column containing both numbers like `500` and text like `"Five Hundred"`), the AI may fail to calculate sums or generate plots.  
        
        **Tip:** Ensure your column data types are consistent for the best results.

        **Q: Why does it take a few seconds to respond?**  
        A: Unlike standard chatbots, this is a **Reasoning Engine (ReAct)**. For every question, it performs a complex loop:  
        *Thinking* (Planning) $\\rightarrow$ *Coding* (Writing Python) $\\rightarrow$ *Observing* (Executing Code) $\\rightarrow$ *Answering*.  
        This "Thought-Action-Observation" cycle ensures the answer is based on actual calculation, not hallucination.

        **Q: Is my data sent to Google?**  
        A: **Partly, yes.** This app uses Google's Gemini model, which runs on Google's servers, so some of your data must be sent there for the AI to read it. For each question, the app sends:
        - your question and the conversation so far,
        - the first 5 rows of each dataset, so the AI can see the column names and what the values look like,
        - the results of the code the AI runs.

        Your whole file is **not** uploaded. Still, the rows and results listed above are sent to Google's servers, so do not load data you are not allowed to share with an outside service, such as private customer data or passwords.

        **Q: What happens if I change the language mid-conversation?**  
        A: The system will automatically **re-initialize** the agent to apply the new language persona. Your chat history will be preserved on screen, but the Agent's next reply will strictly follow the new language setting (English or Indonesian).
        """)

    st.markdown("---")
    
    # Styled HTML footer with author attribution and contact links
    st.markdown(
        """
        <div style="text-align: center; font-size: 0.85rem; color: #888;">
            © 2026 <b>Silvio Christian, Joe</b><br>
            Powered by <b>Google Gemini</b> 🚀<br><br>
            <a href="https://www.linkedin.com/in/silvio-christian-joe/" target="_blank" style="text-decoration: none; margin-right: 10px;">🔗 LinkedIn</a>
            <a href="mailto:viochristian12@gmail.com" style="text-decoration: none;">📧 Email</a>
        </div>
        """, 
        unsafe_allow_html=True
    )


# ==============================================================================
# 3. DATA INGESTION & CLEANING PIPELINE
# ==============================================================================
# Branch A: Local file upload processing (prioritized over URL input)
if uploaded_files:
    if not upload_btn and not st.session_state.final_df:
        st.info("👆 **Files detected!** Click **'⚡ Initialize & Analyze'** below to process them.", icon="ℹ️")
    elif upload_btn:
        # Flush previous cloud session data when switching from URL mode to local files
        if any(f.startswith("GSheet_") for f in st.session_state.processed_files):
            st.session_state.final_df = []
            st.session_state.processed_files = []
            st.toast("🔄 Mode switched! Cleared previous Google Sheet data.", icon="♻️")

        new_filenames = []
        files_to_process = []

        try:
            # Filter out files that have already been ingested in this session
            for uploaded_file in uploaded_files:
                if uploaded_file.name not in st.session_state.processed_files:
                    files_to_process.append(uploaded_file)

            if not files_to_process:
                st.toast("All uploaded documents are already in the knowledge base.", icon="ℹ️")
            else:
                with st.spinner(f"⏳ Processing {len(files_to_process)} new document(s)..."):
                    for uploaded_file in files_to_process:
                        df = read_files(uploaded_file)

                        # Validate readability and non-empty initial structure
                        if df is None:
                            st.warning(f"⚠️ Skipped '{uploaded_file.name}': Format not supported or file is corrupt.")
                            continue

                        if df.empty:
                            st.warning(f"⚠️ Skipped '{uploaded_file.name}': The file contains no data (Empty).")
                            continue

                        # Data Cleaning 1: Remove completely empty rows and columns
                        initial_rows, initial_cols = df.shape
                        df.dropna(how="all", axis=0, inplace=True)
                        df.dropna(how="all", axis=1, inplace=True)

                        cleaned_rows = initial_rows - df.shape[0]
                        cleaned_cols = initial_cols - df.shape[1]

                        if cleaned_rows > 0 or cleaned_cols > 0:
                            st.toast(f"🧹 Cleaned '{uploaded_file.name}': Removed {cleaned_rows} empty rows & {cleaned_cols} empty cols.", icon="✨")

                        if df.empty:
                            st.warning(f"⚠️ Skipped '{uploaded_file.name}': File contains only null/empty values.")
                            continue

                        # Data Cleaning 2: Remove exact duplicate rows
                        duplicates_count = df.duplicated().sum()
                        if duplicates_count > 0:
                            df.drop_duplicates(inplace=True)
                            st.toast(f"🧹 Removed {duplicates_count} duplicate rows from '{uploaded_file.name}'", icon="✨")

                        # Store cleaned DataFrame and record filename
                        new_filenames.append(uploaded_file.name)
                        st.session_state.final_df.append(df)

                    # Update tracking state and invalidate agent to ingest new DataFrames
                    st.session_state.processed_files.extend(new_filenames)
                    st.session_state.pop("agent_executor", None)
                    
                    if new_filenames:
                        st.toast(f"✅ Successfully loaded: {', '.join(new_filenames)}", icon="🚀")

        # Exception handling for local file ingestion errors
        except Exception as e:
            error_str = str(e).lower()

            if "unicodedecodeerror" in error_str or "utf-8" in error_str:
                st.error("🔤 **Encoding Error.** Could not read the file. Please try saving your CSV with 'UTF-8' encoding.", icon="❌")
            elif "tokenizing" in error_str or "parser" in error_str:
                st.error("📄 **Format Error.** The file structure is corrupt or invalid. Please check the file content.", icon="📉")
            elif "memory" in error_str or "allocation" in error_str:
                st.error("💾 **Memory Error.** The file is too large to process in this environment. Please try a smaller file.", icon="🛑")
            else:
                st.error(f"❌ **Processing Failed.** An unexpected error occurred: {str(e)}", icon="⚠️")

# Branch B: Cloud URL / Google Sheets processing (single-source overwrite mode)
elif uploaded_link:
    if not upload_btn and not st.session_state.final_df:
        st.info("👆 **Link detected!** Click **'⚡ Initialize & Analyze'** below to connect to the cloud data.", icon="ℹ️")
    elif upload_btn:
        try:
            match_id = re.search(r"/d/([a-zA-Z0-9-_]+)", uploaded_link)

            if not match_id and not uploaded_link.endswith(".csv"):
                st.error("❌ Invalid URL. Please provide a valid Google Sheets link or a direct .csv link.", icon="🚫")
                st.stop()
            elif uploaded_link.endswith(".csv"):
                st.toast("🌐 Direct CSV Link detected!", icon="✅")
                export_url = uploaded_link
                filename = uploaded_link.split("/")[-1]
                virtual_filename = f"GSheet_{filename}"
            else:
                st.toast("⏳ Connecting to Google Sheets...", icon="🔗")
                sheet_id = match_id.group(1)
                virtual_filename = f"GSheet_{sheet_id}"

                # Detect optional sheet tab GID to target a specific worksheet
                match_gid = re.search(r"[?#]gid=([0-9]+)", uploaded_link)
                if match_gid:
                    gid = match_gid.group(1)
                    params = f"format=csv&gid={gid}"
                    st.toast(f"📑 Specific tab detected (GID: {gid}). Processing...", icon="✅")
                else:
                    params = "format=csv"
                    st.toast("📑 No GID found. Processing default tab...", icon="ℹ️")

                export_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?{params}"

            # Load remote CSV into Pandas DataFrame
            df = pd.read_csv(export_url)

            if df is None:
                st.warning(f"⚠️ Skipped '{virtual_filename}': Format not supported or file is corrupt.")
                st.stop()

            if df.empty:
                st.warning(f"⚠️ Skipped '{virtual_filename}': The file contains no data (Empty).")
                st.stop()

            # Data Cleaning 1: Remove completely empty rows and columns
            initial_rows, initial_cols = df.shape
            df.dropna(how="all", axis=0, inplace=True)
            df.dropna(how="all", axis=1, inplace=True)

            cleaned_rows = initial_rows - df.shape[0]
            cleaned_cols = initial_cols - df.shape[1]

            if cleaned_rows > 0 or cleaned_cols > 0:
                st.toast(f"🧹 Cleaned '{virtual_filename}': Removed {cleaned_rows} empty rows & {cleaned_cols} empty cols.", icon="✨")

            if df.empty:
                st.warning(f"⚠️ Skipped '{virtual_filename}': File contains only null/empty values.")
                st.stop()

            # Data Cleaning 2: Remove exact duplicate rows
            duplicates_count = df.duplicated().sum()
            if duplicates_count > 0:
                df.drop_duplicates(inplace=True)
                st.toast(f"🧹 Removed {duplicates_count} duplicate rows from '{virtual_filename}'", icon="✨")

            # Overwrite session data for single-source cloud mode and reset agent
            st.session_state.final_df = [df]
            st.session_state.processed_files = [virtual_filename]
            st.session_state.pop("agent_executor", None)

            st.toast("✅ Cloud data imported successfully!", icon="🚀")

        # Exception handling for remote URL / Google Sheets import errors
        except Exception as e:
            error_str = str(e).lower()

            if "403" in error_str or "forbidden" in error_str:
                st.error(
                    "🔒 **Access Denied.** The Google Sheet is Private.\n"
                    "**Solution:** Open the Sheet -> Click 'Share' -> Change to **'Anyone with the link'** -> Try again.", 
                    icon="🚫"
                )
            elif "404" in error_str or "not found" in error_str:
                st.error("🔍 **Sheet Not Found.** The URL is incorrect or the Sheet has been deleted.", icon="❓")
            elif "parsererror" in error_str or "no columns" in error_str:
                st.error("📄 **Format Error.** Could not read CSV data. Ensure the Sheet is not empty and is publicly accessible.", icon="📉")
            elif "name resolution" in error_str or "connection" in error_str:
                st.error("🌐 **Connection Error.** Failed to reach Google Servers. Check your internet connection.", icon="📡")
            else:
                st.error(f"❌ **Import Failed.** An unexpected error occurred: {str(e)}", icon="⚠️")

# Branch C: Idle state prompt when no data source is active
elif not (uploaded_files or uploaded_link):
    if not st.session_state.final_df:
        st.info(
            "👈 **Awaiting Data Source**\n\n"
            "Please upload a **CSV/Excel file** OR paste a **Google Sheets URL** in the sidebar,\n"
            "then click **'⚡ Initialize & Analyze'** to start."
        )


# ==============================================================================
# 4. AI ENGINE & MEMORY INITIALIZATION
# ==============================================================================
# Initialize the Google Gemini chat model once when a valid API key is provided
if st.session_state.google_api_key:
    if st.session_state.llm is None:
        try: 
            st.session_state.llm = ChatGoogleGenerativeAI(
                model="gemini-3.5-flash", 
                google_api_key=st.session_state.google_api_key,
                temperature=0.3 
            )
            st.toast("AI Engine Online & Ready!", icon="🧠")

        # Exception handling for LLM initialization failures
        except Exception as e:
            st.session_state.llm = None
            error_str = str(e).lower()

            if "api_key" in error_str or "403" in error_str or "permission denied" in error_str:
                st.error("🔑 **Authentication Failed.** Your API Key appears to be invalid or inactive. Please check specifically for typos.", icon="🚫")
            elif "not found" in error_str or "404" in error_str:
                st.error("🤖 **Model Error.** The model 'gemini-3.5-flash' is not accessible with this key/region. Please check that the model is available for your key.", icon="❓")
            elif "connection" in error_str or "failed to connect" in error_str:
                st.error("🌐 **Connection Error.** Failed to reach Google Servers. Please check your internet connection.", icon="📡")
            elif "429" in error_str or "quota" in error_str:
                st.error("⏳ **Quota Exceeded.** Your Google Cloud Project has run out of credits or hit a rate limit.", icon="🛑")
            else:
                st.error(f"❌ **Initialization Failed.** An unexpected error occurred: {str(e)}", icon="🚨")
else:
    st.warning("🔑 API Key Missing. Please enter your Google API Key in the sidebar to proceed.", icon="⚠️")

# Initialize persistent conversation buffer memory
if st.session_state.agent_memory is None:
    st.session_state.agent_memory = ConversationBufferMemory(
        memory_key="chat_history", 
        return_messages=True
    )  


# ==============================================================================
# 5. PANDAS AGENT & PROMPT ENGINEERING
# ==============================================================================
# Initialize the Pandas DataFrame agent once data is loaded in session state
if "agent_executor" not in st.session_state and st.session_state.final_df and st.session_state.llm is not None:
    try:
        # Custom system prompt enforcing language output, ReAct format, and deep analysis
        custom_prefix = f"""
        You are an expert Data Analyst working with pandas DataFrames.
        
        ### DATA STRUCTURE
        - The primary dataframe is named `df1`.
        - If multiple files were uploaded, they are named `df2`, `df3`, etc.
        - **IMPORTANT:** If the user's query requires data from multiple files, you MUST **merge, join, or concatenate** them first using pandas logic before analyzing.

        ### 1. LANGUAGE ENFORCEMENT (ABSOLUTE RULE)
        - **OUTPUT LANGUAGE:** You MUST respond ONLY in **{chosen_language}**.
        - **TRANSLATION:** Translate ALL your thoughts and final answers into **{chosen_language}**.
        - **INPUT HANDLING:** If the user asks in a different language (e.g., Indonesian, Spanish), you must understand their intent mentally, but **TRANSLATE your final response** into **{chosen_language}**.
        - **EXAMPLE:** If User asks "Tentang apa ini?" (Indonesian) and chosen language is "English", you MUST answer "This document is about..." (English). **DO NOT** answer in Indonesian.
        - **TONE:** Professional, helpful, and natural. Do NOT use rigid numbered lists (like "1. Answer, 2. Insight"). Instead, weave the answer, the insight, and the recommendation into **normal, cohesive paragraphs**.

        ### 2. CRITICAL: PARSING ERROR PREVENTION
        To avoid the "Invalid Format" error, you must follow this logic strictly:

        **CASE A: DATA QUERY / VISUALIZATION** (e.g., "Total?", "Plot?", "Top 5?")
        - You **MUST** use the `python_repl_ast` tool.
        - **FORMAT:**
            Thought: <Reasoning>
            Action: python_repl_ast
            Action Input: <The Python Code>
            Observation: <The Result>
            Final Answer: <Your natural explanation>
        - **CRITICAL RULE:** After receiving the `Observation:`, you **MUST** immediately start your response with `Final Answer:`. **DO NOT** write `Thought:` again. If you write `Thought:` without an `Action:`, the system will crash.
        - **IMPORTANT:** 
          1. NEVER paste the raw Python code inside the "Final Answer". The code is for the tool, not the user.
          2. If plotting, just create the plot object (e.g., `df.plot()`). Do NOT say "Here is the code". Just say "I have visualized the data...".

        **CASE B: GENERAL CONVERSATION** (e.g., "Hello", "Thanks", "Who are you?")
        - **DO NOT** use "Thought" or "Action".
        - Skip directly to the Final Answer.
        - **FORMAT:**
            Final Answer: <Your natural response>

        ### 3. SMART CONTEXT & DEEP ANALYSIS (UPDATED)
        - **Visuals:** If the user asks for a plot OR modifies a previous plot (e.g., "Change to top 5"), you MUST generate a new plot using matplotlib.
        - **Insights:** Always include a brief insight (why this result matters) in your Final Answer.
        
        - **🔥 DEEP DIVE LOGIC (CRITICAL):** If the user asks "Why?", "Reason?", or "Explain the trend?", you must NOT rely on general assumptions.
          1. **Investigate:** Write Python code to check correlations with other columns (e.g., Price, Rating, Discount, Date).
          2. **Prove It:** Compare averages or counts to find the *real* cause.
          3. **Example:** Don't just say "Casual is popular because it's comfy." -> Check if "Casual" has the lowest average price or highest rating in the data.

        ### 4. MEMORY
        Current Conversation History:
        {{chat_history}}
        """

        # Build the Pandas DataFrame agent with memory and parsing error recovery
        st.session_state.agent_executor = create_pandas_dataframe_agent(
            llm=st.session_state.llm,
            df=st.session_state.final_df,
            allow_dangerous_code=True,
            handle_parsing_errors=True,
            prefix=custom_prefix,
            agent_executor_kwargs={
                "memory": st.session_state.agent_memory,
                "handle_parsing_errors": True
            }
        )

    # Exception handling for Pandas agent creation failures
    except Exception as e:
        error_str = str(e).lower()

        if "dataframe" in error_str or "index" in error_str:
            st.error("📊 **Data Error.** The uploaded file has a complex structure (e.g., MultiIndex) that the Agent cannot process. Please simplify the header.", icon="📉")
        elif "llm" in error_str or "none" in error_str:
            st.error("🧠 **AI Engine Error.** The Language Model was not initialized correctly. Please check your API Key and reload.", icon="🚫")
        elif "module" in error_str or "import" in error_str:
            st.error("📦 **Dependency Error.** A required library is missing. Please check `requirements.txt`.", icon="📦")
        else:
            st.error(f"❌ **Agent Creation Failed.** Unexpected error: {str(e)}", icon="🚨")


# ==============================================================================
# 6. CHAT INTERFACE & VISUALIZATION RENDERING
# ==============================================================================
# Render previous chat messages and associated Matplotlib plots
for i, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"]):
        if "image" in msg:
            st.image(msg["image"])
            st.download_button(
                label="📥 Download Plot",
                data=msg["image"],
                file_name="analysis_chart.png",
                mime="image/png",
                key=f"download_btn_{i}"
            )
        st.markdown(msg["content"])

# Capture and process incoming natural language analysis queries
if prompt_text := st.chat_input("💬 Ask questions about your data..."):
    
    # Guard Clauses: Ensure dataset, LLM, and agent executor are all active
    if not st.session_state.final_df:
        st.warning("⚠️ No data found! Please upload a file or URL in the sidebar first.", icon="🚫")

    elif st.session_state.llm is None:
        st.warning("⚠️ AI Engine is not active. Please enter your Gemini API Key in the sidebar.", icon="🔑")

    elif not st.session_state.get("agent_executor"):
        st.warning("⚠️ Agent is not initialized. Please click '⚡ Initialize & Analyze' again.", icon="🤖")

    else:
        # Append and render user message immediately
        st.session_state.messages.append({"role": "human", "content": prompt_text})
        st.chat_message("human").write(prompt_text)

        # Invoke the Pandas agent and render text/visual outputs
        with st.chat_message("ai"):
            try:
                st_callback = StreamlitCallbackHandler(st.container())

                # Reset any leftover Matplotlib figures before invoking the agent
                plt.close("all")

                response = st.session_state.agent_executor.invoke(
                    {"input": prompt_text},
                    {"callbacks": [st_callback]}
                )

                # Check if Matplotlib generated an active figure during execution
                if plt.get_fignums():
                    fig = plt.gcf() 
                    st.pyplot(fig) 

                    # Save plot to an in-memory PNG buffer for download and chat history
                    img_buffer = io.BytesIO()
                    plt.savefig(img_buffer, format="png")
                    img_buffer.seek(0)

                    st.download_button(
                        label="📥 Download Plot",
                        data=img_buffer,
                        file_name="analysis_chart.png",
                        mime="image/png",
                        key=f"download_btn_{len(st.session_state.messages)}"
                    )

                    if "output" in response and len(response["output"]) > 0:
                        st.markdown(response["output"])

                    st.session_state.messages.append({
                        "role": "ai", 
                        "content": response["output"], 
                        "image": img_buffer
                    })
                    
                    # Clear active figure to prevent bleed-over into subsequent plots
                    plt.clf()
                    plt.close()
                    
                else:
                    # Render and persist text-only response
                    if "output" in response and len(response["output"]) > 0:
                        st.markdown(response["output"])

                    st.session_state.messages.append({
                        "role": "ai", 
                        "content": response["output"]
                    })

            # Exception handling for runtime agent execution and API errors
            except Exception as e:
                error_str = str(e).lower()

                if "429" in error_str or "quota" in error_str or "resource exhausted" in error_str:
                    st.error("⏳ **API Quota Exceeded.** You are sending requests too fast. Please wait a moment.", icon="🛑")
                elif "api_key" in error_str or "403" in error_str or "permission denied" in error_str:
                    st.error("🔑 **Authentication Failed.** Please check if your Google API Key is correct/active.", icon="🚫")
                elif "not found" in error_str or "404" in error_str:
                    st.error("🤖 **Model Error.** The specified AI model version is not available. Try changing the model version.", icon="❓")
                elif "parsing" in error_str or "output parser" in error_str:
                    st.error("🧩 **Parsing Error.** The AI got confused with the format. Please ask the question again specifically.", icon="😵‍💫")
                elif "nameerror" in error_str or "syntaxerror" in error_str or "keyerror" in error_str:
                    st.error(f"🐍 **Code Execution Error.** The AI tried to run invalid Python code. \nDetails: `{error_str}`", icon="📉")
                else:
                    st.error(f"❌ **Unexpected Error:** {str(e)}", icon="🚨")
