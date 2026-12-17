
import streamlit as st
import random

from pathlib import Path

ASSETS = Path(__file__).parent / "assets"

# ページ設定
st.set_page_config(
    page_title="囚人のジレンマ",
    page_icon="🤝",
    layout="centered"
)

# デザイン
st.markdown("""
<style>
.main {
    max-width: 600px;
    margin: auto;
}
.stButton button {
    width: 100%;
    min-height: 48px;
    border-radius: 12px;
    font-weight: bold;
}
h1 {
    text-align: center;
}
</style>
""", unsafe_allow_html=True)

# ゲームの初期化
if "round" not in st.session_state:
    st.session_state.round = 1
    st.session_state.player_score = 0
    st.session_state.cpu_score = 0
    st.session_state.history = []
    st.session_state.finished = False

# タイトル
st.title("🤝 囚人のジレンマ")
st.caption("あなたは相手を信頼できる？")

st.divider()

# ルール説明
with st.expander("ゲームのルール"):
    st.write("""
    全5回の対戦です。

    | あなた | 相手 | あなたの得点 | 相手の得点 |
    |---|---|---:|---:|
    | 協力 | 協力 | 3 | 3 |
    | 協力 | 裏切り | 0 | 5 |
    | 裏切り | 協力 | 5 | 0 |
    | 裏切り | 裏切り | 1 | 1 |

    相手の選択は毎回ランダムです。
    """)

# 得点表示
col1, col2 = st.columns(2)

with col1:
    st.metric("あなたの得点", st.session_state.player_score)

with col2:
    st.metric("コンピュータ", st.session_state.cpu_score)

# ゲーム中
if not st.session_state.finished:

    st.progress((st.session_state.round - 1) / 5)

    st.subheader(f"第 {st.session_state.round} 回戦")

    col1, col2 = st.columns(2)

with col1:
    st.image(ASSETS / "player.png")
    st.caption("あなた")

with col2:
    st.image(ASSETS / "opponent.png")
    st.caption("相手")

    def show_dialogue(name, message):
    st.markdown(
        f"""
        <div style="
            background-color: #252B36;
            color: white;
            padding: 18px;
            border-radius: 12px;
            margin: 12px 0;
        ">
            <b>{name}</b>
            <p>{message}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    show_dialogue(
    "相手",
    "……俺たち、協力すれば助かるんだよな。"
)

    st.write("あなたの行動を選んでください。")

    with st.form("choice_form"):
        choice = st.radio(
            "どちらを選ぶ？",
            ["🤝 協力する", "⚡ 裏切る"],
            index=None
        )

        submitted = st.form_submit_button(
            "選択を決定する",
            use_container_width=True
        )

    if submitted:
        if choice is None:
            st.warning("選択してください。")
        else:
            player = "協力" if "協力" in choice else "裏切り"
            cpu = random.choice(["協力", "裏切り"])

            if player == "協力" and cpu == "協力":
                p, c = 3, 3
            elif player == "協力" and cpu == "裏切り":
                p, c = 0, 5
            elif player == "裏切り" and cpu == "協力":
                p, c = 5, 0
            else:
                p, c = 1, 1

            st.session_state.player_score += p
            st.session_state.cpu_score += c

            st.session_state.history.append({
                "回戦": st.session_state.round,
                "あなた": player,
                "相手": cpu,
                "あなたの得点": p,
                "相手の得点": c
            })

            st.session_state.round += 1

            if st.session_state.round > 5:
                st.session_state.finished = True

            st.rerun()

# 結果表示
if st.session_state.history:

    st.divider()
    st.subheader("対戦履歴")

    st.table(st.session_state.history)

# ゲーム終了
if st.session_state.finished:

    st.divider()
    st.header("🏆 最終結果")

    p = st.session_state.player_score
    c = st.session_state.cpu_score

    if p > c:
        st.success("あなたの勝利！")
    elif p < c:
        st.error("コンピュータの勝利！")
    else:
        st.info("引き分け！")

    st.metric("最終得点", f"{p} : {c}")

    st.subheader("あなたの選択傾向")

    cooperation = sum(
        1 for h in st.session_state.history
        if h["あなた"] == "協力"
    )

    betrayal = 5 - cooperation

    st.write(f"協力：{cooperation}回")
    st.write(f"裏切り：{betrayal}回")

    if cooperation > betrayal:
        st.write("あなたは協力を選ぶ傾向がありました。")
    elif betrayal > cooperation:
        st.write("あなたは自分の利益を優先する傾向がありました。")
    else:
        st.write("協力と裏切りをバランスよく選びました。")

    if st.button("もう一度遊ぶ"):
        for key in [
            "round", "player_score", "cpu_score",
            "history", "finished"
        ]:
            del st.session_state[key]
        st.rerun()
