# ==============================================================================
# 0. REQUIRED LIBRARIES & DEPENDENCIES
# ==============================================================================
# Standard library for file extension parsing
import os

# Core web framework and data manipulation library
import streamlit as st
import pandas as pd


# ==============================================================================
# 1. SESSION STATE INITIALIZATION
# ==============================================================================
# Initialize required Streamlit session state keys to prevent KeyError exceptions
def init_state():
    """
    Initializes the Streamlit session state variables if they do not already exist.
    This ensures that the application has the necessary persistent storage for
    messages, uploaded files, the dataframe, the LLM instance, and conversation memory
    before any logic is executed.
    """
    # Initialize chat history list
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Initialize processed filenames tracker
    if "processed_files" not in st.session_state:
        st.session_state.processed_files = []
    
    # Initialize list of loaded DataFrames
    if "final_df" not in st.session_state:
        st.session_state.final_df = []
    
    # Initialize LLM object placeholder
    if "llm" not in st.session_state:
        st.session_state.llm = None
    
    # Initialize conversation memory placeholder
    if "agent_memory" not in st.session_state:
        st.session_state.agent_memory = None


# ==============================================================================
# 2. STATE RESET & CALLBACK HANDLERS
# ==============================================================================
# Perform a soft reset by clearing only chat history while keeping loaded data active
def reset_conversation():
    """
    Clears the chat history specifically.
    This allows the user to start a fresh conversation topic without deleting
    the uploaded data or re-initializing the model.
    """
    st.session_state.messages = []
    if st.session_state.agent_memory is not None:
        st.session_state.agent_memory.clear()    
    st.toast("Chat history cleared!", icon="🧹")


# Perform a full system reset by wiping chat history, files, DataFrames, memory, and agent
def reset_state():
    """
    Performs a full system reset.
    This function clears ALL session state variables, including uploaded files,
    the active dataframe, the LLM, and the agent executor. It effectively
    restarts the user session from scratch.
    """
    st.session_state.messages = []
    st.session_state.processed_files = []
    st.session_state.final_df = []
    st.session_state.agent_memory = None
    st.session_state.llm = None
    
    # Remove active agent executor so it rebuilds on the next initialization
    st.session_state.pop("agent_executor", None)
    
    st.toast("System state has been fully reset!", icon="🔄")


# Perform a hard reset on all session components when the API key is modified
def change_on_api_key():
    """
    Callback function triggered when the user modifies the Google API Key input.
    It performs a hard reset of the session (clearing messages, files, and model)
    to ensure security and force the agent to re-initialize with the new credentials.
    """
    st.session_state.messages = []
    st.session_state.processed_files = []
    st.session_state.final_df = []
    st.session_state.agent_memory = None
    st.session_state.llm = None
    
    # Remove active agent executor so it rebuilds with the new API key
    st.session_state.pop("agent_executor", None)
    
    st.toast("API Key changed. Session refreshed.", icon="🔑")


# Invalidate the active agent executor to apply a new language prompt
def change_on_lan():
    """
    Triggered when the user modifies the 'Language' selection in the sidebar.
    This performs a specific reset to ensure the new language preference is 
    injected into the Agent's system prompt.
    """
    # Remove active agent executor so it rebuilds with the updated language prompt
    st.session_state.pop("agent_executor", None)
    
    st.toast("Language preference updated! Reconfiguring AI Agent...", icon="🌐")


# ==============================================================================
# 3. FILE INGESTION UTILITIES
# ==============================================================================
# Read uploaded CSV or Excel files into a Pandas DataFrame
def read_files(uploaded_file):
    """
    Reads an uploaded file object and converts it into a pandas DataFrame.
    
    Args:
        uploaded_file: The file object returned by streamlit's file_uploader.
        
    Returns:
        pd.DataFrame: The loaded data if the format is valid (.csv or .xlsx).
        None: If the file extension is not supported.
    """
    filenames = uploaded_file.name.lower()
    ext = os.path.splitext(filenames)[-1]

    # Load file based on validated extension
    if ext == ".csv" and filenames.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    elif ext == ".xlsx" and filenames.endswith(".xlsx"):
        df = pd.read_excel(uploaded_file)
    else:
        df = None

    return df
