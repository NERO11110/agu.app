import streamlit as st


def apply_custom_css():
  st.markdown(
      """
    <link href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@500;700;900&display=swap" rel="stylesheet">

    <style>
    /* 全体背景 */
    html, body, .stApp, [data-testid="stAppViewContainer"] {
        background-color: #F8FAFC !important;
        font-family: 'Zen Maru Gothic', -apple-system, sans-serif !important;
        color: #0F172A !important;
    }

    /* 文字色固定 */
    p, span, div, label, h1, h2, h3, h4, h5, h6, .stMarkdown {
        color: #0F172A !important;
        font-family: 'Zen Maru Gothic', sans-serif !important;
    }

    header[data-testid="stHeader"] {
        background-color: transparent !important;
    }
    
    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 2.5rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
        max-width: 420px !important;
        margin: 0 auto !important;
    }

    /* 所持コインカード */
    .custom-card {
        background-color: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 18px !important;
        padding: 18px 24px !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.03) !important;
        margin-bottom: 20px !important;
    }

    /* ========================================================
       ★ ホーム画面の 1x4 メニューボタン用デザイン
       ======================================================== */
    div[class*="st-key-nav_"] button {
        height: 68px !important;
        border-radius: 18px !important;
        margin-bottom: 6px !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.04) !important;
    }

    div[class*="st-key-nav_"] button p {
        font-size: 1.15rem !important;
        font-weight: 800 !important;
    }

    /* テキスト入力フォーム */
    div[data-baseweb="input"] {
        border-radius: 12px !important;
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
    }
    
    div[data-baseweb="input"] input {
        color: #0F172A !important;
        background-color: #FFFFFF !important;
    }

    div[data-testid="stNotification"] {
        border-radius: 14px !important;
    }

    /* ========================================================
       ★ サブ画面（ファーム・ショップなど）の通常ボタンを白に統一
       ======================================================== */
    div[data-testid="stButton"] > button {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 12px !important;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.03) !important;
        transition: all 0.2s ease !important;
    }

    div[data-testid="stButton"] > button p {
        color: #0F172A !important;
        font-weight: 700 !important;
    }

    /* ホバー時のスタイル */
    div[data-testid="stButton"] > button:hover {
        border-color: #10B981 !important;
        background-color: #F0FDF4 !important;
    }

    div[data-testid="stButton"] > button:hover p {
        color: #10B981 !important;
    }

    /* disabled（押せない状態のボタン）も黒くつぶれないようにする */
    div[data-testid="stButton"] > button:disabled {
        background-color: #F1F5F9 !important;
        border-color: #E2E8F0 !important;
        opacity: 0.7 !important;
    }

    div[data-testid="stButton"] > button:disabled p {
        color: #94A3B8 !important;
    }

    div[data-testid="stDialog"] h2,
    div[role="dialog"] h2 {
      font-size: 1.15rem !important; /* 文字サイズを小さく調整（お好みで 1.05rem〜1.2rem に変更） */
      white-space: nowrap !important; /* 強制的に1行に収める */
      line-height: 1.4 !important;
    }

    div[data-testid="stDialog"] > div > div {
      padding: 1.2rem 1rem !important;
    }
    </style>
    """,
      unsafe_allow_html=True,
  )
