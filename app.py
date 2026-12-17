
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
.dialogue {
    background-color: #252B36;
    color: white;
    padding: 20px;
    border-radius: 12px;
    margin: 15px 0;
    line-height: 1.8;
}
.dialogue-name {
    font-size: 14px;
    color: #AABBD0;
    font-weight: bold;
    margin-bottom: 8px;
}
</style>
""", unsafe_allow_html=True)


# 会話データ
dialogues = {
    1: "……俺たち、協力すれば助かるんだよな。",
    2: "さっきの選択、本当に信じていいのか？",
    3: "お前はまだ、俺を信じているのか。",
    4: "もう一度だけ、信じてみてもいいか？",
    5: "これが最後だ。お前の答えを聞かせてくれ。"
}


# 会話表示関数
def show_dialogue(name, message):
    st.markdown(
        f"""
        <div class="dialogue">
            <div class="dialogue-name">{name}</div>
            {message}
        </div>
        """,
        unsafe_allow_html=True
    )


# ゲーム初期化
defaults = {
    "round": 1,
    "player_score": 0,
    "cpu_score": 0,
    "history": [],
    "finished": False,
    "last_result": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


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
    st.metric("相手の得点", st.session_state.cpu_score)


# ゲーム中
if not st.session_state.finished:

    round_num = st.session_state.round

    st.divider()
    st.progress((round_num - 1) / 5)

    st.subheader(f"第 {round_num} 回戦")

    # キャラクター表示
    col1, col2 = st.columns(2)

    with col1:
        st.image(ASSETS / "player.png")
        st.caption("あなた")

    with col2:
        st.image(ASSETS / "opponent.png")
        st.caption("相手")

    # 前回の結果と反応
    if st.session_state.last_result:
        result = st.session_state.last_result

        st.info(
            f"あなた：{result['player']} / "
            f"相手：{result['cpu']}"
        )

        show_dialogue("相手", result["reaction"])

    # 現在の回戦の会話
    show_dialogue("相手", dialogues[round_num])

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

            # 得点計算
            if player == "協力" and cpu == "協力":
                p, c = 3, 3
                reaction = "……よかった。お互い協力できたな。"

            elif player == "協力" and cpu == "裏切り":
                p, c = 0, 5
                reaction = "……信じてくれたのに、悪かったな。"

            elif player == "裏切り" and cpu == "協力":
                p, c = 5, 0
                reaction = "そうか……俺はお前を信じていたのに。"

            else:
                p, c = 1, 1
                reaction = "……結局、お互いを信じられなかったな。"

            # 得点更新
            st.session_state.player_score += p
            st.session_state.cpu_score += c

            # 履歴保存
            st.session_state.history.append({
                "回戦": round_num,
                "あなた": player,
                "相手": cpu,
                "あなたの得点": p,
                "相手の得点": c
            })

            # 結果とセリフを保存
            st.session_state.last_result = {
                "player": player,
                "cpu": cpu,
                "reaction": reaction
            }

            # 回戦更新
            st.session_state.round += 1

            if st.session_state.round > 5:
                st.session_state.finished = True

            st.rerun()


# 対戦履歴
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
        st.error("相手の勝利！")

    else:
        st.info("引き分け！")

    st.metric("最終得点", f"{p} : {c}")

    # 最後のセリフ
    if p > c:
        show_dialogue(
            "相手",
            "……君の勝ちだ。最後まで、自分の選択を貫いたんだな。"
        )

    elif p < c:
        show_dialogue(
            "相手",
            "……俺の勝ちか。でも、本当にこれでよかったのかな。"
        )

    else:
        show_dialogue(
            "相手",
            "……引き分けか。俺たちは似た者同士だったのかもしれないな。"
        )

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

        for key in defaults:
            if key in st.session_state:
                del st.session_state[key]

        st.rerun()
