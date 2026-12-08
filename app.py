import streamlit as st
import DB
import farm
import shop
import inv
import charge
import style

# ページ全体の初期設定
st.set_page_config(
    page_title="スマートアグリ",
    page_icon="🌱",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# データベース初期化
DB.init_db()

# 共通CSSの適用
style.apply_custom_css()

# --- session_state の初期化 ---
if "current_screen" not in st.session_state:
    st.session_state.current_screen = "home"

# チュートリアル管理用の状態
if "tutorial_done" not in st.session_state:
    st.session_state.tutorial_done = False  # 初回は未完了(False)にする
if "tutorial_step" not in st.session_state:
    st.session_state.tutorial_step = 1

if "coin" not in st.session_state:
    coin, tomato, strawberry, lettuce, basil, babyleaf = DB.load_data()
    st.session_state.coin = coin
    st.session_state["ミニトマト_seeds"] = tomato
    st.session_state["いちご_seeds"] = strawberry
    st.session_state["サニーレタス_seeds"] = lettuce
    st.session_state["バジル_seeds"] = basil
    st.session_state["ベビーリーフ_seeds"] = babyleaf

if "farms" not in st.session_state or "harvested_crops" not in st.session_state:
    farms, harvested_crops = DB.load_farm_data()
    st.session_state.farms = farms
    st.session_state.harvested_crops = harvested_crops


# ---------------------------------------------------------
# チュートリアル用ダイアログ（3ステップ紙芝居）
# ---------------------------------------------------------
@st.dialog("🌱 スマートアグリの使い方")
def show_tutorial_dialog():
    step = st.session_state.tutorial_step

    if step == 1:
        st.markdown("#### 1 / 3：スマートアグリとは？")
        st.write("スマホからコンテナ内の野菜を育てて、収穫を楽しめるスマート農業アプリです。")
        st.info("🎁 まずは初期プレゼントの **1,000 yen** を使って、野菜づくりを始めてみましょう！")

        st.write("")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("スキップ", use_container_width=True):
                st.session_state.tutorial_done = True
                st.session_state.tutorial_step = 1
                st.rerun()
        with col2:
            if st.button("次へ →", type="primary", use_container_width=True):
                st.session_state.tutorial_step = 2
                st.rerun()

    elif step == 2:
        st.markdown("#### 2 / 3：野菜を育てる流れ")
        st.markdown(
            """
            1. **🛒 ショップ**：コインで好きな野菜の種を買う
            2. **🌾 ファーム**：3つの区画に種を植える
            3. **💧 お世話**：時間経過で成長！土が乾いたら給水
            """
        )

        st.write("")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("← 戻る", use_container_width=True):
                st.session_state.tutorial_step = 1
                st.rerun()
        with col2:
            if st.button("次へ →", type="primary", use_container_width=True):
                st.session_state.tutorial_step = 3
                st.rerun()

    elif step == 3:
        st.markdown("#### 3 / 3：収穫とコインチャージ")
        st.markdown(
            """
            - **✂️ 収穫**：成長度が **100%** になったら収穫！集めた野菜は **「🎒 もちもの」** で確認できます。
            - **💳 チャージ**：コインが足りなくなったら、いつでもチャージして追加できます。
            """
        )

        st.write("")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("← 戻る", use_container_width=True):
                st.session_state.tutorial_step = 2
                st.rerun()
        with col2:
            if st.button("はじめる！", type="primary", use_container_width=True):
                st.session_state.tutorial_done = True
                st.session_state.tutorial_step = 1
                st.rerun()


current_page = st.session_state.current_screen

# ---------------------------------------------------------
# メイン画面（ホーム：1x4 横長カードレイアウト）
# ---------------------------------------------------------
if current_page == "home":
    # 初回起動時のみ自動でチュートリアルを開く
    if not st.session_state.tutorial_done:
        show_tutorial_dialog()

    st.markdown(
        "<h1 style='text-align: center; margin-bottom: 24px; font-size: 1.8rem;'>🌱 スマートアグリ</h1>",
        unsafe_allow_html=True,
    )

    # 所持コインカード（角丸カード）
    st.markdown(
        f"""
        <div style="
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 18px;
            padding: 18px 24px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.03);
            margin-bottom: 24px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        ">
            <span style="font-weight: 700; color: #1E293B; font-size: 1.05rem;">所持コイン</span>
            <span style="font-size: 1.3rem; font-weight: 900; color: #0F172A;">{st.session_state.coin:,} <span style="font-size: 0.85rem; font-weight: 600; color: #475569;">yen</span></span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 1x4 横長カードボタン配置
    if st.button("🌾  ファーム", use_container_width=True, key="nav_farm"):
        st.session_state.current_screen = "farm"
        st.rerun()

    if st.button("🛒  ショップ", use_container_width=True, key="nav_shop"):
        st.session_state.current_screen = "shop"
        st.rerun()

    if st.button("🎒  もちもの", use_container_width=True, key="nav_inv"):
        st.session_state.current_screen = "inv"
        st.rerun()

    if st.button("💳  チャージ", use_container_width=True, key="nav_charge"):
        st.session_state.current_screen = "charge"
        st.rerun()

    st.write("")
    # いつでもチュートリアルを見返せるボタン
    if st.button("❓ 使い方ガイドを見る", use_container_width=True, key="open_tutorial"):
        st.session_state.tutorial_step = 1
        show_tutorial_dialog()

# ---------------------------------------------------------
# サブ画面へのルーティング処理
# ---------------------------------------------------------
elif current_page == "farm":
    farm.show()

elif current_page == "shop":
    shop.show()

elif current_page == "inv":
    inv.show()

elif current_page == "charge":
    charge.show()
