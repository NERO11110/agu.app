from datetime import datetime
import streamlit as st
import DB

CROPS = {
    "ミニトマト": {"seed_price": 297, "market_price": 330, "harvest_val": 500, "icon": "🍅", "grow_minutes": 60},
    "いちご": {"seed_price": 540, "market_price": 600, "harvest_val": 800, "icon": "🍓", "grow_minutes": 120},
    "サニーレタス": {"seed_price": 180, "market_price": 200, "harvest_val": 300, "icon": "🥬", "grow_minutes": 30},
    "バジル": {"seed_price": 225, "market_price": 250, "harvest_val": 350, "icon": "🌿", "grow_minutes": 45},
    "ベビーリーフ": {"seed_price": 198, "market_price": 220, "harvest_val": 320, "icon": "🥗", "grow_minutes": 20},
}


def get_latest_snapshot():
    current_hour = datetime.now().hour
    if current_hour < 9:
        return "昨日の 21:00"
    elif current_hour < 15:
        return "本日の 09:00"
    elif current_hour < 21:
        return "本日の 15:00"
    else:
        return "本日の 21:00"


def calculate_growth(crop_data):
    if not crop_data or "planted_at" not in crop_data:
        return crop_data.get("growth", 0)

    if crop_data.get("growth", 0) >= 100:
        return 100

    planted_time = datetime.fromisoformat(crop_data["planted_at"])
    elapsed_seconds = (datetime.now() - planted_time).total_seconds()

    crop_info = CROPS.get(crop_data["name"], {})
    total_grow_seconds = crop_info.get("grow_minutes", 60) * 60

    calculated = int((elapsed_seconds / total_grow_seconds) * 100)
    return min(calculated, 100)


def _save_all_seeds():
    DB.save_data(
        st.session_state.coin,
        st.session_state.get("ミニトマト_seeds", 0),
        st.session_state.get("いちご_seeds", 0),
        st.session_state.get("サニーレタス_seeds", 0),
        st.session_state.get("バジル_seeds", 0),
        st.session_state.get("ベビーリーフ_seeds", 0),
    )


def show():
    col_nav, col_debug = st.columns([2, 1])
    with col_nav:
        if st.button("← ホームへ", key="farm_back_home_top", use_container_width=True):
            st.session_state.current_screen = "home"
            st.rerun()

    with col_debug:
        debug_mode = st.checkbox("🛠️ デバッグ")

    st.markdown("<h3 style='margin: 8px 0 4px 0;'>🌾 スマート農業コンテナ</h3>",
                unsafe_allow_html=True)

    # 所持金と種のコンパクト表示
    seeds_badges = " ".join([
        f"<span style='background:#F1F5F9; padding:2px 6px; border-radius:6px; font-size:0.78rem;'>{data['icon']}{st.session_state.get(f'{name}_seeds', 0)
                                                                                                                  }</span>"
        for name, data in CROPS.items()
    ])

    st.markdown(
        f"""
        <div class="custom-card" style="padding: 12px 14px; margin-bottom: 12px;">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <span style="font-weight: 700; font-size: 0.95rem;">💰 所持金: {st.session_state.coin:,} yen</span>
                <span style="font-size: 0.75rem; color: #10B981; font-weight: 700;">● 稼働中</span>
            </div>
            <div style="margin-top: 8px; display:flex; flex-wrap:wrap; gap:4px;">
                <span style="font-size: 0.78rem; color: #64748B; margin-right:2px;">所持種:</span>
                {seeds_badges}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    photo_time = get_latest_snapshot()
    st.caption(f"📷 定時カメラ更新: {photo_time}（スマホ最適化・縦カード表示）")

    # スマホ幅（420px）で押しやすい1列縦積みカード
    for i in range(3):
        crop_data = st.session_state.farms[i]

        with st.container(border=True):
            if crop_data is None:
                st.markdown(
                    f"**【区画 {i + 1}】** <span style='color:#64748B; font-size:0.85rem;'>📷 空き区画</span>", unsafe_allow_html=True)

                selected_crop = st.selectbox(
                    "植える作物を選ぶ",
                    list(CROPS.keys()),
                    format_func=lambda x: f"{CROPS[x]['icon']} {x}（所持: {st.session_state.get(f'{x}_seeds', 0)}個）",
                    key=f"select_{i}",
                    label_visibility="collapsed",
                )

                seed_key = f"{selected_crop}_seeds"
                current_seeds = st.session_state.get(seed_key, 0)
                price = CROPS[selected_crop]["seed_price"]

                if current_seeds > 0:
                    if st.button(
                        f"{CROPS[selected_crop]['icon']} {selected_crop}を植える（残り{current_seeds}個）",
                        key=f"plant_{i}",
                        type="primary",
                        use_container_width=True,
                    ):
                        st.session_state[seed_key] -= 1
                        st.session_state.farms[i] = {
                            "name": selected_crop,
                            "growth": 0,
                            "icon": CROPS[selected_crop]["icon"],
                            "planted_at": datetime.now().isoformat(),
                            "is_watered": False,
                        }
                        DB.save_farm_data(st.session_state.farms,
                                          st.session_state.harvested_crops)
                        _save_all_seeds()
                        st.toast(f"🌱 区画{i + 1}に{selected_crop}を定植しました！")
                        st.rerun()
                else:
                    # 種がない場合はショップへ戻らずその場で購入＆植え付けできる最短導線
                    if st.button(
                        f"🛒 種を買ってすぐ植える（{price} Coins）",
                        key=f"quick_buy_plant_{i}",
                        use_container_width=True,
                    ):
                        if st.session_state.coin >= price:
                            st.session_state.coin -= price
                            st.session_state.farms[i] = {
                                "name": selected_crop,
                                "growth": 0,
                                "icon": CROPS[selected_crop]["icon"],
                                "planted_at": datetime.now().isoformat(),
                                "is_watered": False,
                            }
                            DB.save_farm_data(
                                st.session_state.farms, st.session_state.harvested_crops)
                            _save_all_seeds()
                            st.toast(f"🎉 {selected_crop}を購入して区画{i + 1}に植えました！")
                            st.rerun()
                        else:
                            st.warning("コインが不足しています！下のボタンからチャージしてください。")
                            if st.button("💳 コインをチャージする", key=f"go_charge_{i}", use_container_width=True):
                                st.session_state.current_screen = "charge"
                                st.rerun()

            else:
                prev_growth = crop_data.get("growth", 0)
                growth = calculate_growth(crop_data)
                crop_data["growth"] = growth

                if prev_growth < 100 and growth >= 100:
                    DB.save_farm_data(st.session_state.farms,
                                      st.session_state.harvested_crops)

                crop_icon = crop_data.get("icon", "🌱")
                crop_name = crop_data["name"]
                is_watered = crop_data.get("is_watered", False)

                # カード上部：区画タイトルとステータスバッジ
                status_badge = "🎉 収穫適期" if growth >= 100 else (
                    "💧 土壌最適" if is_watered else "⚠️ 要給水")
                st.markdown(
                    f"""
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                        <span style="font-weight:700; font-size:1rem;">【区画 {i + 1}】 {crop_icon} {crop_name}</span>
                        <span style="font-size:0.8rem; font-weight:700; color:#0F172A;">{status_badge}（{growth}%）</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                st.progress(growth / 100)

                # 左にカメラ画像、右に操作ボタンを配置して縦スクロール量を節約
                col_img, col_act = st.columns([1.1, 1.3])
                with col_img:
                    camera_image_url = "https://smartagri-jp.com/images/upload/2024/03/150aac2b245774b9f802e38d7e3b0acb.jpg"
                    st.image(
                        camera_image_url, caption=f"撮影: {photo_time}", use_container_width=True)

                with col_act:
                    if growth < 100:
                        if not is_watered:
                            st.caption("土壌が乾いています")
                            if st.button("💧 給水する", key=f"water_{i}", type="primary", use_container_width=True):
                                crop_data["is_watered"] = True
                                DB.save_farm_data(
                                    st.session_state.farms, st.session_state.harvested_crops)
                                st.toast(f"💧 区画{i + 1}に給水しました！")
                                st.rerun()
                        else:
                            st.caption("水分量は最適に保たれています")
                            st.button(
                                "💧 給水済み", key=f"watered_{i}", disabled=True, use_container_width=True)

                        if debug_mode:
                            if st.button("⚡ [DBG] 100%", key=f"dbg_{i}", use_container_width=True):
                                crop_data["growth"] = 100
                                DB.save_farm_data(
                                    st.session_state.farms, st.session_state.harvested_crops)
                                st.toast(f"⚡ 区画{i + 1}を収穫可能にしました")
                                st.rerun()
                    else:
                        st.caption("食べ頃に育ちました！")
                        if st.button("✂️ 収穫する", key=f"harvest_{i}", type="primary", use_container_width=True):
                            harvested_item = {
                                "name": crop_name, "icon": crop_icon}
                            st.session_state.farms[i] = None

                            if "harvested_crops" not in st.session_state:
                                st.session_state.harvested_crops = []
                            st.session_state.harvested_crops.append(
                                harvested_item)

                            DB.save_farm_data(
                                st.session_state.farms, st.session_state.harvested_crops)
                            st.balloons()
                            st.toast(f"🎉 {crop_name}を収穫し「もちもの」へ送りました！")
                            st.rerun()

    # 片手操作用：画面下部にもホーム戻るボタンを設置
    st.write("")
    if st.button("🏠 ホームへ戻る", key="farm_back_home_bottom", use_container_width=True):
        st.session_state.current_screen = "home"
        st.rerun()
