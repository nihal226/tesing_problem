import streamlit as st


def apply_styles():
    st.markdown("""
        <style>

        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1200px;
        }

        [data-testid="stSidebar"] {
            border-right: 1px solid #334155;
        }

        .stButton > button {
            border-radius: 10px;
            font-weight: 600;
            min-height: 42px;
        }

        [data-testid="stChatMessage"] {
            border-radius: 12px;
            padding: 15px;
            margin-bottom: 10px;
            background-color: #1E293B;
        }

        [data-testid="stMetric"] {
            background-color: #1E293B;
            border: 1px solid #334155;
            padding: 20px;
            border-radius: 12px;
        }

        </style>
    """, unsafe_allow_html=True)