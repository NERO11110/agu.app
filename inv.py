import random
from datetime import datetime, timedelta
import streamlit as st
import DB


def show():
    col_top1, col_top2 = st.columns(2)
    with col_top1:
        if st.button("← ホームへ", key="inv_back_home_top", use_container_width=True):
            st.session_state.current_screen = "home"
            st.rerun()
    with col_top2:
        if st.button("🌾 ファームへ", key="inv_go_farm_top", use_container_width=True):
            st.session_state.current_screen = "farm"
            st.rerun()

    st.markdown("<h3 style='margin: 10px 0 4px 0;'>🎒 もちもの（収穫ボックス）</h3>",
                unsafe_allow_html=True)
    st.caption("育てた野菜は、スマートコンテナ農園の現地パスワードを発行して受け取れます。")

    harvested = st.session_state.get("harvested_crops", [])

    # 発行済みの入場パスワードがある場合、最上部にチケット風カードを表示
    active_ticket = st.session_state.get("pickup_ticket")
    if active_ticket:
        st.markdown(
            f"""
            <div style="background: linear-gradient(135deg, #065F46 0%, #10B981 100%); color: white; padding: 16px; border-radius: 14px; margin: 12px 0; box-shadow: 0 4px 12px rgba(16, 185, 129, 0.25);">
                <div style="font-size: 0.78rem; opacity: 0.9; font-weight: 700;">🔑 スマートコンテナ現地入場パス</div>
                <div style="font-size: 1.8rem; font-weight: 800; letter-spacing: 4px; text-align: center; background: rgba(255,255,255,0.15); padding: 8px; border-radius: 8px; margin: 8px 0;">
                    {active_ticket['code']}
                </div>
                <div style="font-size: 0.85rem; display: flex; justify-content: space-between;">
                    <span>対象: {active_ticket['icon']} {active_ticket['name']}</span>
                    <span>有効期限: {active_ticket['expires']}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("✅ 現地での受け取りを完了する（パス消去）", key="complete_pickup", use_container_width=True):
            st.session_state.pickup_ticket = None
            st.toast("🎉 野菜の受け取りが完了しました！ありがとうございました。")
            st.rerun()

    st.write("---")

    # 収穫した野菜がない場合
    if not harvested:
        st.markdown(
            """
            <div style="background-color: #F8FAFC; border: 1px dashed #CBD5E1; padding: 24px 16px; border-radius: 12px; text-align: center; margin: 12px 0;">
                <div style="font-size: 2rem; margin-bottom: 6px;">🌱</div>
                <div style="font-weight: 700; color: #334155; margin-bottom: 4px;">まだ収穫した野菜がありません</div>
                <div style="font-size: 0.85rem; color: #64748B;">ファームで種を育てて、成長度100%になったら収穫しましょう！</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("🌾 ファームで野菜を育てる →", type="primary", use_container_width=True):
            st.session_state.current_screen = "farm"
            st.rerun()
    else:
        # 種類ごとに個数を集計してカード表示
        summary = {}
        for item in harvested:
            name = item["name"]
            if name not in summary:
                summary[name] = {"icon": item.get("icon", "🥬"), "count": 0}
            summary[name]["count"] += 1

        st.markdown(f"**📦 収穫済みストック（合計 {len(harvested)} 個）**")

        for name, data in summary.items():
            with st.container(border=True):
                col_info, col_btn = st.columns([1.4, 1.2])
                with col_info:
                    st.markdown(
                        f"<div style='font-size: 1.05rem; font-weight: 700;'>{data['icon']} {name}</div>"
                        f"<div style='font-size: 0.85rem; color: #10B981; font-weight: 700; margin-top: 2px;'>所持数: {data['count']} 個</div>",
                        unsafe_allow_html=True,
                    )
                with col_btn:
                    if st.button("🔑 受取パス発行", key=f"pickup_{name}", type="primary", use_container_width=True):
                        # 対象を1つ消費してパスコードを発行
                        for idx, item in enumerate(st.session_state.harvested_crops):
                            if item["name"] == name:
                                st.session_state.harvested_crops.pop(idx)
                                break

                        DB.save_farm_data(st.session_state.farms,
                                          st.session_state.harvested_crops)

                        code = f"{random.randint(100, 999)}-{random.randint(100, 999)}"
                        expires = (datetime.now() + timedelta(hours=24)).strftime("%m/%d %H:%M")
                        st.session_state.pickup_ticket = {
                            "name": name,
                            "icon": data["icon"],
                            "code": code,
                            "expires": expires,
                        }
                        st.toast(f"🔑 {name}の現地入場パスワードを発行しました！")
                        st.rerun()

    # 画面下部にも戻るボタンを設置（片手操作対応）
    st.write("")
    if st.button("🏠 ホームへ戻る", key="inv_back_home_bottom", use_container_width=True):
        st.session_state.current_screen = "home"
        st.rerun()
