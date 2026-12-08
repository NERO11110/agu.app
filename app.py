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
if "show_tutorial" not in st.session_state:
    st.session_state.show_tutorial = True   # 初回起動時は開いた状態にする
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
# チュートリアル用ダイアログ（4ステップ充実版）
# ---------------------------------------------------------
@st.dialog("🌱 スマートアグリ ガイド")
def show_tutorial_dialog():
    step = st.session_state.tutorial_step
    total_steps = 4

    # ステップ進行インジケーター（● ● ○ ○）
    dots = " ".join(
        ["🟢" if i == step else "⚪" for i in range(1, total_steps + 1)])
    st.markdown(
        f"<div style='text-align: center; font-size: 0.9rem; margin-bottom: 12px;'>{dots} <span style='color: #64748B; font-weight: 600;'>Step {step} / {total_steps}</span></div>",
        unsafe_allow_html=True,
    )

    if step == 1:
        st.markdown("### 🏙️ スマホの中に、自分だけの農園を")
        st.write("「スマートアグリ」は、都市にいながら**実際のスマートコンテナ農園**と繋がり、野菜づくりを楽しめる次世代農業アプリです。")
        st.markdown(
            """
            <div style="background-color: #ECFDF5; border-left: 4px solid #10B981; padding: 12px 14px; border-radius: 8px; margin: 12px 0;">
                <div style="font-weight: 700; color: #065F46; margin-bottom: 4px;">🎁 初回スタート特典！</div>
                <div style="font-size: 0.9rem; color: #047857;">今なら <b>1,000 yen</b> 分のコインをプレゼント中！まずは好きな野菜の種を買ってみましょう。</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    elif step == 2:
        st.markdown("### 🛒 1. ショップで種を選ぼう")
        st.write("市場価格より**約10%お得**な特別価格で、5種類の野菜の種（苗）を購入できます。")
        st.markdown(
            """
            <div style="background-color: #F8FAFC; border: 1px solid #E2E8F0; padding: 12px 14px; border-radius: 10px; margin: 10px 0; font-size: 0.9rem;">
                🍅 <b>ミニトマト</b>：甘くて美味しい定番<br>
                🍓 <b>いちご</b>：コンテナ制御に最適<br>
                🥬 <b>サニーレタス</b>：シャキシャキ食感<br>
                🌿 <b>バジル</b>：摘みたての豊かな香り<br>
                🥗 <b>ベビーリーフ</b>：短期間で育つ初心者向け
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption("※ コインが足りなくなったら「💳 チャージ」からいつでも追加できます。")

    elif step == 3:
        st.markdown("### 🌾 2. ファームでお世話＆観察")
        st.write("「🌾 ファーム」には **3つの栽培区画** があります。購入した種を植えると、時間経過でリアルに成長します！")
        st.markdown(
            """
            - **📷 定時カメラ監視**：1日4回更新されるカメラで育ち具合をチェック！
            - **💧 自動給水ボタン**：土壌が乾いたらワンタップで遠隔水やり。
            - **🛠️ デバッグ機能**：このβ版では画面右上の `🛠️ デバッグ` から一瞬で成長度100%にできます。
            """
        )

    elif step == 4:
        st.markdown("### 🎒 3. 収穫＆リアル受け取り！")
        st.write("成長度が **100%** になったら「✂️ 収穫」ボタンをタップ！収穫した野菜は「🎒 もちもの」にストックされます。")
        st.markdown(
            """
            <div style="background-color: #FFFBEB; border-left: 4px solid #F59E0B; padding: 12px 14px; border-radius: 8px; margin: 12px 0;">
                <div style="font-weight: 700; color: #92400E; margin-bottom: 4px;">🔑 現地入場パスワード発行</div>
                <div style="font-size: 0.9rem; color: #B45309;">育てた野菜は、もちもの画面から<b>入場パスワード</b>を発行して、実際のスマートコンテナ農園で受け取ることができます！</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")
    # ナビゲーションボタン（1ページ目はスキップ/次へ、最終ページは戻る/はじめる！）
    col1, col2 = st.columns(2)
    with col1:
        if step == 1:
            if st.button("スキップ", use_container_width=True):
                st.session_state.tutorial_done = True
                st.session_state.show_tutorial = False
                st.session_state.tutorial_step = 1
                st.rerun()
        else:
            if st.button("← 戻る", use_container_width=True):
                st.session_state.tutorial_step -= 1
                st.rerun()

    with col2:
        if step < total_steps:
            if st.button("次へ →", type="primary", use_container_width=True):
                st.session_state.tutorial_step += 1
                st.rerun()
        else:
            if st.button("🌱 はじめる！", type="primary", use_container_width=True):
                st.session_state.tutorial_done = True
                st.session_state.show_tutorial = False
                st.session_state.tutorial_step = 1
                st.rerun()


current_page = st.session_state.current_screen

# ---------------------------------------------------------
# メイン画面（ホーム：1x4 横長カードレイアウト）
# ---------------------------------------------------------
if current_page == "home":
    # show_tutorial が True の間はダイアログを表示し続ける
    if st.session_state.show_tutorial:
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
        st.session_state.show_tutorial = True
        st.rerun()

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
