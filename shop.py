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
        "icon": "🥗",
        "desc": "短期間で収穫可能。初心者にも安心のミックス。",
    },
}


def show():
    col_top1, col_top2 = st.columns(2)
    with col_top1:
        if st.button("← ホームへ", key="shop_back_home_top", use_container_width=True):
            st.session_state.current_screen = "home"
            st.rerun()
    with col_top2:
        if st.button("🌾 ファームへ行く", key="shop_go_farm_top", use_container_width=True):
            st.session_state.current_screen = "farm"
            st.rerun()

    st.markdown("<h3 style='margin: 10px 0 6px 0;'>🛒 ショップ</h3>",
                unsafe_allow_html=True)

    col_balance, col_link = st.columns([1.6, 1])
    with col_balance:
        st.markdown(f"**💰 残高: {st.session_state.coin:,} Coins**")
    with col_link:
        if st.button("💳 チャージ", use_container_width=True):
            st.session_state.current_screen = "charge"
            st.rerun()

    # 購入直後に表示するファーム直通バナー
    if st.session_state.get("just_bought_crop"):
        bought_name = st.session_state.pop("just_bought_crop")
        st.success(f"✅ {bought_name}の種を購入しました！")
        if st.button("🌾 そのままファームで種を植える →", type="primary", use_container_width=True):
            st.session_state.current_screen = "farm"
            st.rerun()

    st.write("---")
    st.caption("※ 市場一般価格より約10%引きの特別価格です。")

    for name, info in CROPS.items():
        seed_key = f"{name}_seeds"
        if seed_key not in st.session_state:
            st.session_state[seed_key] = 0

        with st.container(border=True):
            col1, col2 = st.columns([1.6, 1])

            with col1:
                st.markdown(
                    f"**{info['icon']} {name} の種**（所持: {st.session_state[seed_key]}個）")
                st.caption(info["desc"])
                st.markdown(
                    f"<span style='font-weight:700; color:#10B981;'>{info['seed_price']} Coins</span> <span style='font-size:0.75rem; color:#94A3B8; text-decoration:line-through;'>{info['market_price']} Coins</span>",
                    unsafe_allow_html=True,
                )

            with col2:
                st.write("")
                if st.button("購入する", key=f"buy_{name}", type="primary", use_container_width=True):
                    if st.session_state.coin >= info["seed_price"]:
                        st.session_state.coin -= info["seed_price"]
                        st.session_state[seed_key] += 1
                        st.session_state["just_bought_crop"] = name

                        DB.save_data(
                            st.session_state.coin,
                            st.session_state.get("ミニトマト_seeds", 0),
                            st.session_state.get("いちご_seeds", 0),
                            st.session_state.get("サニーレタス_seeds", 0),
                            st.session_state.get("バジル_seeds", 0),
                            st.session_state.get("ベビーリーフ_seeds", 0),
                        )
                        st.toast(f"🛒 {name}の種を購入しました！")
                        st.rerun()
                    else:
                        st.warning("残高不足です！チャージしてください。")

    # 画面下部にも戻る・ファームボタンを配置
    st.write("")
    col_b1, col_b2 = st.columns(2)
    with col_b1:
        if st.button("🏠 ホームへ戻る", key="shop_back_home_bottom", use_container_width=True):
            st.session_state.current_screen = "home"
            st.rerun()
    with col_b2:
        if st.button("🌾 ファームへ行く", key="shop_go_farm_bottom", use_container_width=True):
            st.session_state.current_screen = "farm"
            st.rerun()
