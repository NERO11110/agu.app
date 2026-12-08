import streamlit as st
import DB
import farm
import shop
import inv
import charge
import style
import streamlit.components.v1 as components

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
# チュートリアル用ダイアログ（チラつきゼロの紙芝居スライド版）
# ---------------------------------------------------------
@st.dialog("🌱 スマートアグリ ガイド")
def show_tutorial_dialog():
    html_code = """
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            margin: 0;
            padding: 0;
            color: #1E293B;
            background: transparent;
        }
        .step-header {
            text-align: center;
            font-size: 0.85rem;
            color: #64748B;
            font-weight: 700;
            margin-bottom: 12px;
        }
        .dot {
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #CBD5E1;
            margin: 0 4px;
            transition: background 0.2s, transform 0.2s;
        }
        .dot.active {
            background: #10B981;
            transform: scale(1.25);
        }
        .slide {
            display: none;
            animation: fadeIn 0.2s ease;
            min-height: 210px;
        }
        .slide.active {
            display: block;
        }
        @keyframes fadeIn {
            from { opacity: 0; transform: translateX(6px); }
            to { opacity: 1; transform: translateX(0); }
        }
        h3 {
            margin: 0 0 10px 0;
            font-size: 1.15rem;
            color: #0F172A;
        }
        p {
            margin: 0 0 10px 0;
            font-size: 0.92rem;
            line-height: 1.55;
            color: #334155;
        }
        .box-green {
            background: #ECFDF5;
            border-left: 4px solid #10B981;
            padding: 10px 12px;
            border-radius: 8px;
            font-size: 0.88rem;
            color: #065F46;
        }
        .box-gray {
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            padding: 10px 12px;
            border-radius: 8px;
            font-size: 0.88rem;
            line-height: 1.6;
        }
        .box-amber {
            background: #FFFBEB;
            border-left: 4px solid #F59E0B;
            padding: 10px 12px;
            border-radius: 8px;
            font-size: 0.88rem;
            color: #92400E;
        }
        .nav-row {
            display: flex;
            gap: 10px;
            margin-top: 16px;
        }
        button {
            flex: 1;
            padding: 10px;
            border-radius: 10px;
            font-size: 0.92rem;
            font-weight: 700;
            cursor: pointer;
            border: 1px solid #CBD5E1;
            background: #FFFFFF;
            color: #334155;
            transition: opacity 0.15s;
        }
        button:hover {
            opacity: 0.85;
        }
        button.primary {
            background: #10B981;
            color: #FFFFFF;
            border: none;
        }
        button:disabled {
            opacity: 0.35;
            cursor: default;
        }
    </style>

    <div class="step-header">
        <span class="dot active" id="dot-0"></span>
        <span class="dot" id="dot-1"></span>
        <span class="dot" id="dot-2"></span>
        <span class="dot" id="dot-3"></span>
        <span style="margin-left: 8px;" id="step-label">1 / 4</span>
    </div>

    <!-- Step 1 -->
    <div class="slide active" id="slide-0">
        <h3>🏙️ スマホの中に、自分だけの農園を</h3>
        <p>「スマートアグリ」は、都市にいながら<b>実際のスマートコンテナ農園</b>と繋がり、野菜づくりを楽しめる農業アプリです。</p>
        <div class="box-green">
            <b>🎁 初回スタート特典！</b><br>
            今なら <b>1,000 yen</b> 分のコインをプレゼント中！まずは好きな野菜の種を買ってみましょう。
        </div>
    </div>

    <!-- Step 2 -->
    <div class="slide" id="slide-1">
        <h3>🛒 1. ショップで種を選ぼう</h3>
        <p>市場価格より<b>約10%お得</b>な特別価格で、5種類の野菜の種を購入できます。</p>
        <div class="box-gray">
            🍅 <b>ミニトマト</b>：甘くて美味しい定番<br>
            🍓 <b>いちご</b>：コンテナ制御に最適<br>
            🥬 <b>サニーレタス</b>：シャキシャキ食感<br>
            🌿 <b>バジル</b>：摘みたての豊かな香り<br>
            🥗 <b>ベビーリーフ</b>：短期間で育つ初心者向け
        </div>
    </div>

    <!-- Step 3 -->
    <div class="slide" id="slide-2">
        <h3>🌾 2. ファームでお世話＆観察</h3>
        <p><b>3つの栽培区画</b>に種を植えると、時間経過でリアルに成長します。</p>
        <div class="box-gray">
            📷 <b>定時カメラ</b>：1日4回の写真で成長を確認<br>
            💧 <b>自動給水</b>：土が乾いたらワンタップで給水<br>
            🛠️ <b>デバッグ機能</b>：デモ時は右上のデバッグから一瞬で100%に
        </div>
    </div>

    <!-- Step 4 -->
    <div class="slide" id="slide-3">
        <h3>🎒 3. 収穫＆リアル受け取り！</h3>
        <p>成長度が <b>100%</b> になったら「✂️ 収穫」をタップ！集めた野菜は「🎒 もちもの」に入ります。</p>
        <div class="box-amber">
            <b>🔑 現地入場パスワード発行</b><br>
            もちもの画面からパスワードを発行すると、実際のコンテナ農園で野菜を受け取れます！
        </div>
    </div>

    <div class="nav-row">
        <button id="prev-btn" onclick="changeSlide(-1)" disabled>← 戻る</button>
        <button id="next-btn" class="primary" onclick="changeSlide(1)">次へ →</button>
    </div>

    <script>
        let current = 0;
        const total = 4;

        function changeSlide(dir) {
            document.getElementById("slide-" + current).classList.remove("active");
            document.getElementById("dot-" + current).classList.remove("active");

            current += dir;

            document.getElementById("slide-" + current).classList.add("active");
            document.getElementById("dot-" + current).classList.add("active");
            document.getElementById("step-label").innerText = (current + 1) + " / " + total;

            document.getElementById("prev-btn").disabled = (current === 0);
            const nextBtn = document.getElementById("next-btn");
            if (current === total - 1) {
                nextBtn.style.visibility = "hidden";
            } else {
                nextBtn.style.visibility = "visible";
            }
        }
    </script>
    """
    components.html(html_code, height=325)

    if st.button("🌱 はじめる！（閉じる）", type="primary", use_container_width=True):
        st.session_state.tutorial_done = True
        st.session_state.show_tutorial = False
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

st.markdown(
    """
    <style>
    /* 上部のヘッダー・Deploy・メニューを非表示 */
    header[data-testid="stHeader"],
    .stAppDeployButton,
    #MainMenu {
        display: none !important;
        visibility: hidden !important;
    }

    /* 下部のフッター・Streamlit Cloudの王冠バッジなどを非表示 */
    footer,
    div[data-testid="stStatusWidget"],
    div[data-testid="stDecoration"],
    .viewerBadge_container__r5tak,
    .viewerBadge_link__qRIco,
    [class^="viewerBadge_"] {
        display: none !important;
        visibility: hidden !important;
    }

    /* 上部の余白を詰める */
    .block-container {
        padding-top: 1rem !important;
        padding-bottom: 2rem !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
