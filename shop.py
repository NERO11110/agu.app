import streamlit as st
import DB

CROPS = {
    "ミニトマト": {
        "seed_price": 297,
        "market_price": 330,
        "icon": "🍅",
        "desc": "鮮度による味が抜群。甘くて美味しい定番。",
    },
    "いちご": {
        "seed_price": 540,
        "market_price": 600,
        "icon": "🍓",
        "desc": "コンテナ環境制御に最適。芳醇な香りと甘み。",
    },
    "サニーレタス": {
        "seed_price": 180,
        "market_price": 200,
        "icon": "🥬",
        "desc": "すくすく育つ。シャキシャキ食感の新鮮レタス。",
    },
    "バジル": {
        "seed_price": 225,
        "market_price": 250,
        "icon": "🌿",
        "desc": "摘みたての香りが格別。料理を引き立てます。",
    },
    "ベビーリーフ": {
        "seed_price": 198,
        "market_price": 220,
        "icon": "🧹",
        "desc": "短期間で収穫可能。初心者にも安心のミックス。",
    },
}


def show():
    if st.button("← ホームに戻る", key="shop_back_home"):
        st.session_state.current_screen = "home"
        st.rerun()

    st.markdown("<h2 style='margin-top: 10px;'>🛒 ショップ</h2>",
                unsafe_allow_html=True)

    col_balance, col_link = st.columns([2, 1])

    with col_balance:
        st.markdown(f"### 💰 所持コイン: **{st.session_state.coin:,} Coins**")

    with col_link:
        if st.button("💳 チャージする", use_container_width=True):
            st.session_state.current_screen = "charge"
            st.rerun()

    st.write("---")
    st.markdown("### 🌱 種（苗）の購入")
    st.caption("※ 表示価格は市場一般価格より約10%引きの特別価格となっています。")

    for name, info in CROPS.items():
        seed_key = f"{name}_seeds"
        if seed_key not in st.session_state:
            st.session_state[seed_key] = 0

        with st.container():
            col1, col2, col3 = st.columns([3, 2, 2])

            with col1:
                st.markdown(f"#### {info['icon']} {name} の種")
                st.caption(info["desc"])

            with col2:
                st.write(f"価格: **{info['seed_price']} Coins**")
                st.caption(f"（市場参考: ~{info['market_price']} Coins）")
                st.write(f"所持数: **{st.session_state[seed_key]} 個**")

            with col3:
                if st.button(f"購入する", key=f"buy_{name}"):
                    if st.session_state.coin >= info["seed_price"]:
                        st.session_state.coin -= info["seed_price"]
                        st.session_state[seed_key] += 1

                        DB.save_data(
                            st.session_state.coin,
                            st.session_state.get("ミニトマト_seeds", 0),
                            st.session_state.get("いちご_seeds", 0),
                            st.session_state.get("サニーレタス_seeds", 0),
                            st.session_state.get("バジル_seeds", 0),
                            st.session_state.get("ベビーリーフ_seeds", 0),
                        )

                        st.success(f"{name} の種を購入しました！")
                        st.rerun()
                    else:
                        st.warning("残高が不足しています！チャージしてください。")

            st.write("---")
