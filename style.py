import streamlit as st


def apply_theme():

    background = "#FFF8FC"
    surface = "#FFFFFF"
    text = "#302039"
    secondary = "#78677F"
    accent = "#D92F83"
    border = "#F0DCE9"
    input_bg = "#FFFFFF"
    chat_bg = "#FFF0F7"
    chat_text = "#302039"

    st.markdown(
        f"""
        <style>

        /* Main Background */
        .stApp {{
            background-color: {background} !important;
            color: {text} !important;
        }}

        /* Header */
        [data-testid="stHeader"] {{
            background-color: {background} !important;
        }}

        /* Sidebar */
        [data-testid="stSidebar"] {{
            background-color: {surface} !important;
        }}

        [data-testid="stSidebar"] * {{
            color: {text} !important;
        }}

        /* Headings */
        .stApp h1,
        .stApp h2,
        .stApp h3,
        .stApp h4,
        .stApp h5,
        .stApp h6 {{
            color: {text} !important;
            font-weight: 700;
        }}

        /* General Text */
        .stApp p,
        .stApp label,
        .stApp li,
        .stApp span {{
            color: {text};
        }}

        /* Dashboard Cards */
        .ova-card {{
            background-color: {surface};
            border: 1px solid {border};
            border-radius: 14px;
            padding: 22px 18px;
            min-height: 135px;
        }}

        .ova-card .card-label {{
            color: {secondary} !important;
            font-size: 15px;
            font-weight: 600;
            margin: 0 0 12px 0;
        }}

        .ova-card .card-value {{
            color: {accent} !important;
            font-size: 27px;
            margin: 0 0 8px 0;
        }}

        .ova-card .card-description {{
            color: {secondary} !important;
            font-size: 13px;
            margin: 0;
        }}

        /* Inputs */
        .stApp input,
        .stApp textarea {{
            background-color: {input_bg} !important;
            color: {text} !important;
            -webkit-text-fill-color: {text} !important;
            border: 1px solid {border} !important;
            border-radius: 8px !important;
        }}

        .stApp input::placeholder,
        .stApp textarea::placeholder {{
            color: {secondary} !important;
            -webkit-text-fill-color: {secondary} !important;
            opacity: 1 !important;
        }}

        /* Selectbox */
        [data-baseweb="select"] > div {{
            background-color: {input_bg} !important;
            border-color: {border} !important;
        }}

        [data-baseweb="select"] *,
        [data-baseweb="select"] input {{
            color: {text} !important;
            -webkit-text-fill-color: {text} !important;
        }}

        /* Dropdown */
        [data-baseweb="popover"],
        [data-baseweb="popover"] li,
        [data-baseweb="popover"] [role="option"] {{
            background-color: #FFFFFF !important;
            color: {text} !important;
        }}

        [data-baseweb="popover"] li *,
        [data-baseweb="popover"] [role="option"] * {{
            color: {text} !important;
        }}

        /* Date, Time and Number Inputs */
        [data-testid="stDateInput"] input,
        [data-testid="stTimeInput"] input,
        [data-testid="stNumberInput"] input {{
            background-color: {input_bg} !important;
            color: {text} !important;
            -webkit-text-fill-color: {text} !important;
        }}

        /* Metrics */
        [data-testid="stMetric"] {{
            background-color: {surface} !important;
            padding: 20px;
            border: 1px solid {border};
            border-radius: 14px;
        }}

        [data-testid="stMetricValue"] {{
            color: {accent} !important;
        }}

        [data-testid="stMetricLabel"] {{
            color: {secondary} !important;
        }}

        /* Buttons */
        .stButton > button {{
            background-color: {accent} !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 10px;
            padding: 10px 22px;
            font-weight: 600;
        }}

        .stButton > button * {{
            color: #FFFFFF !important;
        }}

        .stButton > button:hover {{
            background-color: #C92C78 !important;
        }}

        /* Chat Message Bubbles */
        [data-testid="stChatMessage"] {{
            background-color: {chat_bg} !important;
            border: 1px solid {border} !important;
            border-radius: 12px !important;
            padding: 12px 16px !important;
        }}

        /* Chat Message Text */
        [data-testid="stChatMessage"] p,
        [data-testid="stChatMessage"] li,
        [data-testid="stChatMessage"] strong,
        [data-testid="stChatMessage"] em,
        [data-testid="stChatMessage"] span,
        [data-testid="stChatMessage"] code {{
            color: {chat_text} !important;
            -webkit-text-fill-color: {chat_text} !important;
        }}

        /* Chat Input */
        [data-testid="stChatInput"] textarea {{
            background-color: {input_bg} !important;
            color: {text} !important;
            -webkit-text-fill-color: {text} !important;
            border: 1px solid {border} !important;
        }}

        /* Alert Boxes */
        [data-testid="stAlert"] {{
            border-radius: 12px;
        }}

        /* Success */
        [data-testid="stAlert"][kind="success"] * {{
            color: #246B45 !important;
            -webkit-text-fill-color: #246B45 !important;
        }}

        /* Info */
        [data-testid="stAlert"][kind="info"] * {{
            color: #315B86 !important;
            -webkit-text-fill-color: #315B86 !important;
        }}

        /* Warning */
        [data-testid="stAlert"][kind="warning"] * {{
            color: #805515 !important;
            -webkit-text-fill-color: #805515 !important;
        }}

        /* Error */
        [data-testid="stAlert"][kind="error"] * {{
            color: #A12626 !important;
            -webkit-text-fill-color: #A12626 !important;
        }}

        /* Radio and Checkbox */
        [data-testid="stRadio"] label,
        [data-testid="stCheckbox"] label {{
            color: {text} !important;
        }}

        /* Expanders */
        [data-testid="stExpander"] {{
            background-color: {surface} !important;
            border: 1px solid {border} !important;
            border-radius: 12px !important;
        }}

        /* Dividers */
        hr {{
            border-color: {border} !important;
        }}

        /* Tables */
        [data-testid="stDataFrame"] {{
            background-color: {surface} !important;
        }}

        </style>
        """,
        unsafe_allow_html=True
    )
