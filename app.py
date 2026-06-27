import streamlit as st
import random
import time
from dotenv import load_dotenv
import os

# 自作モジュールをインポート
import game_engine as ge

# 環境変数の読み込み
load_dotenv()

# Streamlitのページ設定
st.set_page_config(
    page_title="中小企業M&A交渉カードバトル",
    page_icon="🤝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# カスタムCSSの適用
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;800&family=Noto+Sans+JP:wght@400;700;900&display=swap');
    
    .stApp {
        background: linear-gradient(135deg, #09041a 0%, #0d0622 40%, #170d38 80%, #05020c 100%);
        color: #ffffff;
        font-family: 'Outfit', 'Noto Sans JP', sans-serif;
    }
    
    h1, h2, h3, h4 {
        font-family: 'Outfit', 'Noto Sans JP', sans-serif;
        font-weight: 800;
        letter-spacing: 1px;
        margin: 5px 0;
    }
    
    .main-title {
        background: linear-gradient(90deg, #ffe259, #ffa751, #38ef7d, #12d6df);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        font-size: 2.2rem;
        font-weight: 900;
        margin-bottom: 2px;
        text-shadow: 0 0 25px rgba(18, 214, 223, 0.2);
    }
    
    .subtitle {
        text-align: center;
        color: #a0a0c0;
        font-size: 0.9rem;
        margin-bottom: 12px;
    }
    
    .glass-panel {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 15px;
        padding: 15px;
        box-shadow: 0 10px 25px rgba(0,0,0,0.3);
    }
    
    /* 逆転裁判風: アバター揺れアニメーション */
    @keyframes shake {
        0% { transform: translate(2px, 1px) rotate(0deg); }
        10% { transform: translate(-1px, -2px) rotate(-1deg); }
        20% { transform: translate(-3px, 0px) rotate(1deg); }
        30% { transform: translate(0px, 2px) rotate(0deg); }
        40% { transform: translate(1px, -1px) rotate(1deg); }
        50% { transform: translate(-1px, 2px) rotate(-1deg); }
        60% { transform: translate(-3px, 1px) rotate(0deg); }
        70% { transform: translate(2px, 1px) rotate(-1deg); }
        80% { transform: translate(-1px, -1px) rotate(1deg); }
        90% { transform: translate(2px, 2px) rotate(0deg); }
        100% { transform: translate(1px, -2px) rotate(-1deg); }
    }
    
    .shake-effect {
        animation: shake 0.15s;
        animation-iteration-count: infinite;
    }
    
    /* 逆転裁判風: 画面フラッシュ効果 */
    @keyframes flash {
        0% { background-color: rgba(255, 255, 255, 0.95); }
        100% { background-color: transparent; }
    }
    .flash-active {
        animation: flash 0.4s ease-out;
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        pointer-events: none;
        z-index: 9999;
    }
    
    /* 逆転裁判風吹き出し */
    .objection-bubble {
        background: #e74c3c;
        border: 4px solid #ffffff;
        color: #ffffff;
        padding: 10px 20px;
        border-radius: 10px;
        font-size: 2rem;
        font-weight: 900;
        text-align: center;
        letter-spacing: 5px;
        box-shadow: 0 0 30px rgba(231, 76, 60, 0.8);
        text-shadow: 2px 2px 0px #000;
        margin-bottom: 15px;
        animation: shake 0.3s;
    }

    .president-card {
        border-radius: 15px;
        padding: 10px;
        background: rgba(20, 15, 35, 0.85);
        border: 2px solid;
        text-align: center;
        display: flex;
        align-items: center;
        gap: 15px;
    }
    
    .president-card img {
        width: 80px;
        height: 80px;
        border-radius: 10px;
        object-fit: cover;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .chat-box {
        border: 2px solid #3d2b5c;
        background: rgba(10, 5, 20, 0.85);
        border-radius: 12px;
        padding: 12px;
        height: 250px;
        overflow-y: auto;
        box-shadow: 0 0 15px rgba(61, 43, 92, 0.3);
    }

    .msg-player {
        border-left: 4px solid #12d6df;
        background: rgba(18, 214, 223, 0.05);
        border-radius: 0 8px 8px 0;
        padding: 6px 10px;
        margin-bottom: 6px;
        font-size: 0.88rem;
    }

    .msg-seller {
        border-left: 4px solid #ffd32a;
        background: rgba(255, 211, 42, 0.05);
        border-radius: 0 8px 8px 0;
        padding: 6px 10px;
        margin-bottom: 6px;
        font-size: 0.88rem;
        font-weight: 600;
    }

    .msg-system {
        border-left: 4px solid #38ef7d;
        background: rgba(56, 239, 125, 0.05);
        border-radius: 0 8px 8px 0;
        padding: 6px 10px;
        margin-bottom: 6px;
        font-size: 0.85rem;
        color: #a8ff78;
    }
    
    .evidence-box {
        border: 1px solid rgba(56, 239, 125, 0.3);
        background: rgba(56, 239, 125, 0.03);
        border-radius: 8px;
        padding: 8px;
        margin-bottom: 6px;
        font-size: 0.8rem;
    }

    /* M&A手札カードのデザイン */
    .ma-card {
        background: linear-gradient(135deg, rgba(25, 15, 55, 0.95) 0%, rgba(12, 6, 28, 0.98) 100%);
        border: 2px solid #583f8c;
        border-radius: 12px;
        padding: 10px;
        text-align: center;
        box-shadow: 0 5px 12px rgba(0,0,0,0.5);
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
        height: 145px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    
    .ma-card-playable {
        border-color: #12d6df;
        box-shadow: 0 0 10px rgba(18, 214, 223, 0.2);
    }
    
    .ma-card-playable:hover {
        transform: translateY(-5px);
        border-color: #38ef7d;
        box-shadow: 0 8px 20px rgba(56, 239, 125, 0.35);
    }
    
    .ma-card-unplayable {
        opacity: 0.5;
        border-color: #332244;
        cursor: not-allowed;
    }
    
    .card-title {
        font-weight: 700;
        font-size: 0.88rem;
        color: #ffffff;
        margin-bottom: 3px;
    }
    
    .card-desc {
        font-size: 0.72rem;
        color: #a0a0c0;
        text-align: left;
        line-height: 1.25;
        flex-grow: 1;
        margin-bottom: 5px;
    }
    
    /* ガイドナビ */
    .guide-banner {
        background: linear-gradient(90deg, rgba(18, 214, 223, 0.15), rgba(56, 239, 125, 0.15));
        border: 1px solid #12d6df;
        border-radius: 10px;
        padding: 8px 15px;
        font-size: 0.88rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 12px;
        box-shadow: 0 0 15px rgba(18, 214, 223, 0.1);
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# セッション状態の初期化
if "api_key" not in st.session_state:
    st.session_state.api_key = os.getenv("GEMINI_API_KEY", "")
if "step" not in st.session_state:
    st.session_state.step = 1
if "role" not in st.session_state:
    st.session_state.role = "buyer"
if "selected_scenario_id" not in st.session_state:
    st.session_state.selected_scenario_id = None
if "price" not in st.session_state:
    st.session_state.price = 0
if "hp" not in st.session_state:
    st.session_state.hp = 50
if "guard" not in st.session_state:
    st.session_state.guard = 100
if "turn" not in st.session_state:
    st.session_state.turn = 1
if "hints" not in st.session_state:
    st.session_state.hints = []
if "confronted" not in st.session_state:
    st.session_state.confronted = []
if "hand" not in st.session_state:
    st.session_state.hand = []
if "history" not in st.session_state:
    st.session_state.history = []
if "emotion" not in st.session_state:
    st.session_state.emotion = "neutral"
if "last_played_log" not in st.session_state:
    st.session_state.last_played_log = ""
if "avatar_url" not in st.session_state:
    st.session_state.avatar_url = None
if "objection_active" not in st.session_state:
    st.session_state.objection_active = False
if "enemy_counter_active" not in st.session_state:
    st.session_state.enemy_counter_active = False
if "enemy_counter_card" not in st.session_state:
    st.session_state.enemy_counter_card = None
if "enemy_counter_msg" not in st.session_state:
    st.session_state.enemy_counter_msg = ""
if "play_sfx" not in st.session_state:
    st.session_state.play_sfx = None

# サイドバー: APIキーの隠蔽化（漏洩防止のためにアコーディオン内に配置し、初期値は閉じる）
with st.sidebar:
    st.markdown("### ⚙️ 交渉ツール設定")
    with st.sidebar.expander("🔑 APIキー設定 (デモ用非公開)", expanded=False):
        input_key = st.text_input(
            "Google AI Studio API Key",
            value=st.session_state.api_key,
            type="password",
            help="デモ中に他の人にAPIキーが見えないよう、デフォルトで折りたたんでいます。"
        )
        if input_key != st.session_state.api_key:
            st.session_state.api_key = input_key
            st.rerun()
        
    st.divider()
    if st.button("🔄 ゲームを完全にリセット", use_container_width=True):
        st.session_state.step = 1
        st.session_state.selected_scenario_id = None
        st.session_state.price = 0
        st.session_state.hp = 50
        st.session_state.guard = 100
        st.session_state.turn = 1
        st.session_state.hints = []
        st.session_state.confronted = []
        st.session_state.hand = []
        st.session_state.history = []
        st.session_state.emotion = "neutral"
        st.session_state.last_played_log = ""
        st.session_state.avatar_url = None
        st.session_state.objection_active = False
        st.session_state.enemy_counter_active = False
        st.session_state.enemy_counter_card = None
        st.session_state.enemy_counter_msg = ""
        st.session_state.play_sfx = None
        st.rerun()

# タイトル
st.markdown('<div class="main-title">中小企業M&A交渉カードバトル</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">〜熱血！買収ディール〜</div>', unsafe_allow_html=True)

# ドローヘルパー (APIキーがある場合はAIによる会話文脈連動ドロー！)
def draw_initial_hand(role: str):
    st.session_state.hand = ge.generate_dynamic_cards(
        role,
        st.session_state.selected_scenario_id,
        st.session_state.history,
        st.session_state.hints,
        st.session_state.api_key
    )

# ----------------- 音響効果再生エンジン (JavaScript合成音) -----------------
def trigger_sfx(sfx_type: str):
    js_code = f"""
    <script>
        try {{
            const ctx = new (window.AudioContext || window.webkitAudioContext)();
            const now = ctx.currentTime;
            
            if ("{sfx_type}" === "card") {{
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.type = 'sine';
                osc.frequency.setValueAtTime(600, now);
                osc.frequency.exponentialRampToValueAtTime(900, now + 0.1);
                gain.gain.setValueAtTime(0.08, now);
                gain.gain.exponentialRampToValueAtTime(0.001, now + 0.1);
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.start();
                osc.stop(now + 0.1);
            }} else if ("{sfx_type}" === "objection") {{
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.type = 'triangle';
                osc.frequency.setValueAtTime(160, now);
                osc.frequency.exponentialRampToValueAtTime(30, now + 0.4);
                gain.gain.setValueAtTime(0.35, now);
                gain.gain.exponentialRampToValueAtTime(0.001, now + 0.4);
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.start();
                osc.stop(now + 0.4);
                
                const bufferSize = ctx.sampleRate * 0.12;
                const buffer = ctx.createBuffer(1, bufferSize, ctx.sampleRate);
                const data = buffer.getChannelData(0);
                for (let i = 0; i < bufferSize; i++) {{
                    data[i] = Math.random() * 2 - 1;
                }}
                const noise = ctx.createBufferSource();
                noise.buffer = buffer;
                const noiseGain = ctx.createGain();
                noiseGain.gain.setValueAtTime(0.25, now);
                noiseGain.gain.exponentialRampToValueAtTime(0.001, now + 0.12);
                noise.connect(noiseGain);
                noiseGain.connect(ctx.destination);
                noise.start();
            }} else if ("{sfx_type}" === "damage") {{
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.type = 'sawtooth';
                osc.frequency.setValueAtTime(320, now);
                osc.frequency.linearRampToValueAtTime(80, now + 0.3);
                gain.gain.setValueAtTime(0.18, now);
                gain.gain.exponentialRampToValueAtTime(0.001, now + 0.3);
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.start();
                osc.stop(now + 0.3);
            }} else if ("{sfx_type}" === "victory") {{
                const notes = [523.25, 659.25, 783.99, 1046.50];
                notes.forEach((freq, idx) => {{
                    const osc = ctx.createOscillator();
                    const gain = ctx.createGain();
                    osc.type = 'square';
                    osc.frequency.setValueAtTime(freq, now + idx * 0.12);
                    gain.gain.setValueAtTime(0.05, now + idx * 0.12);
                    gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.12 + 0.4);
                    osc.connect(gain);
                    gain.connect(ctx.destination);
                    osc.start(now + idx * 0.12);
                    osc.stop(now + idx * 0.12 + 0.4);
                }});
            }} else if ("{sfx_type}" === "failure") {{
                const notes = [220.00, 207.65, 196.00];
                notes.forEach((freq, idx) => {{
                    const osc = ctx.createOscillator();
                    const gain = ctx.createGain();
                    osc.type = 'sawtooth';
                    osc.frequency.setValueAtTime(freq, now + idx * 0.18);
                    gain.gain.setValueAtTime(0.12, now + idx * 0.18);
                    gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.18 + 0.55);
                    osc.connect(gain);
                    gain.connect(ctx.destination);
                    osc.start(now + idx * 0.18);
                    osc.stop(now + idx * 0.18 + 0.55);
                }});
            }}
        }} catch(e) {{
            console.error("Web Audio API Error:", e);
        }}
    </script>
    """
    st.components.v1.html(js_code, height=0)

# 音響効果フラグの監視とトリガー
if st.session_state.play_sfx:
    trigger_sfx(st.session_state.play_sfx)
    st.session_state.play_sfx = None

# ----------------- 背景ストーリーの定義 -----------------
STORIES = {
    "kobayashi": {
        "buyer": "老舗「小林和菓子堂」は創業80年、地元で愛される和菓子店です。社長の小林茂さん（72歳）は高齢による健康不安と後継者不足から会社の売却を希望しています。何よりも「伝統の味」と「15名の従業員の雇用」を守ってくれる買い手を探しています。\n\nしかし、噂によると小林社長は重大な「簿外債務」を隠しているようです。診断士であるあなたの使命は、M&A調査（デューデリジェンス）を通じて隠しごとを暴き、買収価格を適正値（5500万円以下）まで引き下げることです。",
        "seller": "あなたは「小林和菓子堂」の小林社長から売却アドバイザーの依頼を受けました。社長は引退を望んでいますが、従業員の雇用を守るため、ハゲタカファンド「ハゲタカアソシエイツ」への売却交渉に臨みます。\n\nハゲタカファンドは甘い言葉を並べますが、その裏では買収後に即座に店を更地にし、土地をデベロッパーへ転売して従業員を全員解雇する「土地転売計画」を企んでいます。彼らの悪意を調査（DD）で暴き、買収交渉で「雇用保障」と「高値売却（6500万円以上）」を勝ち取ってください！"
    },
    "tanaka": {
        "buyer": "「田中革靴工房」は職人気質の田中健一さん（65歳）が手掛ける高級革靴ブランドです。持病の悪化から会社の売却を希望していますが、工房の建物や機械が相当古く、重大なリスクが潜んでいる噂があります。\n\nあなたの使命は、調査で隠された設備の瑕疵（故障寸前の機械など）を暴き出し、買収価格を予算内（4800万円以下）に下げて、安全な買収を成立させることです。",
        "seller": "「田中革靴工房」の田中社長の代理人として、メガアパレル「ファストスタイル」との売却交渉を行います。相手は「技術を残す」と言いますが、裏では国内工房を即時閉鎖し、ブランド名だけを奪って海外委託工場での大量生産に切り替える「職人切り捨て計画」を立てています。\n\n彼らの知財・雇用搾取の裏計画を調査で突きつけ、価格を引き上げ（5500万円以上）、職人たちの生活を守り抜いてください！"
    },
    "alice": {
        "buyer": "画像認識AIスタートアップ「CyberAI」のアリスCEO（29歳）は、さらなるGPUサーバー投資のために大手グループへの買収を希望しています。提示額は1.5億円と高額ですが、基幹コードの権利に重大なライセンス違反があるという噂が...\n\nあなたの使命は、監査（DD）で特許やコードの瑕疵を暴き、買収価格を予算内（9500万円以下）に引き下げることです。",
        "seller": "CyberAIのアリスCEOの代理人として、巨大IT「タイタン・テクノロジー」との売却交渉に臨みます。相手は資金力を盾に強硬に買い叩いてきますが、その裏では「特許権だけを吸い上げ、アリスCEOを含む創業者グループを全員追放して会社を清算する」つもりです。\n\n彼らの身勝手な裏計画を暴いて「異議あり！」を突きつけ、技術の正当な価値（1億2000万円以上）で売却を成立させてください！"
    }
}

# ----------------- ステップ1: 役割選択とシナリオ選択 -----------------
if st.session_state.step == 1:
    st.markdown("#### 🤝 1. あなたの立場（ルート）を選んでください")
    role_cols = st.columns(2)
    
    with role_cols[0]:
        st.markdown("""
        <div style="
            background: rgba(18, 214, 223, 0.05);
            border: 2px solid #12d6df;
            border-radius: 12px;
            padding: 15px;
            text-align: center;
            height: 100%;
        ">
            <span style="font-size: 2.2rem;">💼</span>
            <h4 style="color:#12d6df; margin-top:2px;">買収側（買い手）アドバイザー</h4>
            <p style="font-size: 0.78rem; color:#ccc; line-height: 1.3;">
                買い手企業に雇われた診断士になり、売り手の嘘（簿外債務や設備の故障）をDD（デューデリ）で暴き、買収額を安く引き下げて買収成立を目指します。
            </p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("💼 買収側としてプレイ", use_container_width=True, type="primary"):
            st.session_state.role = "buyer"
            st.session_state.play_sfx = "card"
            st.rerun()
            
    with role_cols[1]:
        st.markdown("""
        <div style="
            background: rgba(255, 75, 43, 0.05);
            border: 2px solid #ff4b2b;
            border-radius: 12px;
            padding: 15px;
            text-align: center;
            height: 100%;
        ">
            <span style="font-size: 2.2rem;">🛡️</span>
            <h4 style="color:#ff4b2b; margin-top:2px;">売却側（売り手）アドバイザー</h4>
            <p style="font-size: 0.78rem; color:#ccc; line-height: 1.3;">
                売り手の中小企業社長を守る診断士になり、買収企業のリストラ計画やブランド強奪といった悪意を暴き、価格を吊り上げて高値売却を目指します。
            </p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🛡️ 売却側としてプレイ", use_container_width=True, type="primary"):
            st.session_state.role = "seller"
            st.session_state.play_sfx = "card"
            st.rerun()
            
    st.divider()
    st.markdown("#### 🏬 2. 対戦相手（案件）を選んでください")
    
    cols = st.columns(3)
    for idx, (sid, sc) in enumerate(ge.SCENARIOS.items()):
        details = sc["buyer_path"] if st.session_state.role == "buyer" else sc["seller_path"]
        
        with cols[idx]:
            st.markdown(f"""
            <div style="
                background: rgba(30, 20, 50, 0.6);
                border: 2px solid {sc['element_color']};
                border-radius: 12px;
                padding: 15px;
                text-align: center;
                box-shadow: 0 8px 18px {sc['bg_glow']};
                height: 100%;
            ">
                <span style="font-size: 2.5rem;">{details['avatar_emoji']}</span>
                <h4 style="margin: 5px 0; color: #ffffff; font-size:1.1rem;">{details['name']}</h4>
                <p style="font-size: 0.8rem; color: #a8ff78; font-weight:700;">{sc['company']}</p>
                <p style="font-size: 0.72rem; color: #bbb; text-align: left; height: 75px; overflow: hidden; line-height: 1.3;">
                    {details['description']}
                </p>
                <div style="
                    background: rgba(0,0,0,0.3);
                    border-radius: 6px;
                    padding: 6px;
                    margin-bottom: 10px;
                    font-size: 0.75rem;
                    text-align: left;
                ">
                    💸 初期オファー: <strong style="color: #ff5e57;">{details['asking_price']}万円</strong><br/>
                    🎯 目標価格: <strong>{details['target_price']}万円{"以下" if st.session_state.role=="buyer" else "以上"}</strong>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button(f"👉 {sc['company']} と交渉", key=f"select_{sid}", use_container_width=True, type="primary"):
                st.session_state.selected_scenario_id = sid
                st.session_state.price = details["asking_price"]
                st.session_state.hp = 60
                st.session_state.guard = 100
                st.session_state.turn = 1
                st.session_state.hints = []
                st.session_state.confronted = []
                
                opening_txt = (
                    f"M&A専門診断士よ、我が「{sc['company']}」の買収交渉をサポートしてくれ。相手は {details['name']}。こちらの予算上限は {details['target_price']}万円。相手の防壁を突破して価格を引き下げるのだ！"
                    if st.session_state.role == "buyer"
                    else
                    f"M&A専門診断士よ、我が社「{sc['company']}」を狙う {details['name']} との売却交渉を頼む。こちらの希望額は最低 {details['target_price']}万円。相手の買収渋りを崩し、価格を吊り上げるのだ！"
                )
                st.session_state.history = [
                    {"role": "system", "text": opening_txt},
                    {"role": "seller", "text": f"交渉開始です。こちらの提示条件は {details['asking_price']}万円 です。余計な調査などせず、この条件で即刻合意いただきたい。"}
                ]
                st.session_state.emotion = "neutral"
                
                with st.spinner("AIアバター画像を生成中..."):
                    avatar_url = ge.generate_president_avatar(
                        details["opponent_avatar_prompt"], 
                        sc["element_color"], 
                        details["avatar_emoji"],
                        st.session_state.api_key
                    )
                    st.session_state.avatar_url = avatar_url
                    
                # 初期手札のドロー (historyをセットした後に呼ぶ)
                draw_initial_hand(st.session_state.role)
                
                st.session_state.play_sfx = "card"
                st.session_state.step = 2 # 案件ブリーフィングへ
                st.rerun()

# ----------------- ステップ2: 案件ブリーフィング（背景ストーリー画面） -----------------
elif st.session_state.step == 2:
    sc = ge.SCENARIOS[st.session_state.selected_scenario_id]
    details = sc["buyer_path"] if st.session_state.role == "buyer" else sc["seller_path"]
    story_text = STORIES[st.session_state.selected_scenario_id][st.session_state.role]
    
    st.markdown("### 📖 案件ブリーフィング（背景ストーリー）")
    
    cols = st.columns([4, 6])
    
    with cols[0]:
        st.markdown(f"""
        <div class="president-card" style="
            border-color: {sc['element_color']};
            box-shadow: 0 0 20px {sc['bg_glow']};
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            justify-content: center;
            height: 150px;
        ">
            <img src="{st.session_state.avatar_url}" style="width: 100px; height: 100px; border-radius:10px; margin-right: 15px;" />
            <div style="text-align: left;">
                <div style="font-size: 1.2rem; font-weight:800;">{details['name']}</div>
                <div style="font-size: 0.9rem; color:{sc['element_color']}; font-weight:700;">{sc['company']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="glass-panel" style="background: rgba(0,0,0,0.2);">
            <h4 style="margin-top: 0; color: #ffe259;">🎯 取引のクリア条件</h4>
            <ul style="font-size: 0.85rem; line-height: 1.6; color: #ddd; margin-left: -20px;">
                <li><strong>あなたの立場:</strong> {"💼 買収側アドバイザー（買い手）" if st.session_state.role=="buyer" else "🛡️ 売却側アドバイザー（売り手）"}</li>
                <li><strong>初期提示額:</strong> <span style="color:#ff5e57; font-weight:700;">{details['asking_price']}万円</span></li>
                <li><strong>目標合意額:</strong> <span style="color:#38ef7d; font-weight:700;">{details['target_price']}万円{"以下" if st.session_state.role=="buyer" else "以上"}</span></li>
                <li><strong>交渉ターン数:</strong> 全 6 ラウンド</li>
                <li><strong>勝利条件:</strong> 心理防壁を 0% にし、目標価格を達成して調印。</li>
                <li><strong>敗北条件:</strong> 信頼HPが 0% になる、またはターン超過。</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
    with cols[1]:
        st.markdown(f"""
        <div class="glass-panel" style="min-height: 320px; display: flex; flex-direction: column; justify-content: space-between;">
            <div>
                <h4 style="color: #12d6df; margin-top: 0; margin-bottom: 15px;">🔍 ストーリー背景とあなたの任務</h4>
                <p style="font-size: 0.95rem; line-height: 1.7; color: #eee; white-space: pre-line; margin-bottom: 20px;">
                    {story_text}
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("👉 会議室に入り、交渉バトルを開始する", type="primary", use_container_width=True):
            st.session_state.play_sfx = "objection"
            st.session_state.step = 3 # カードバトルへ
            st.rerun()

# ----------------- ステップ3: メインカードバトル盤面 -----------------
elif st.session_state.step == 3:
    sc = ge.SCENARIOS[st.session_state.selected_scenario_id]
    details = sc["buyer_path"] if st.session_state.role == "buyer" else sc["seller_path"]
    
    # 敗北判定
    if st.session_state.hp <= 0 or st.session_state.turn > 6:
        st.session_state.play_sfx = "failure"
        st.session_state.step = 4
        st.rerun()
        
    deal_possible = st.session_state.guard <= 0
    
    # 逆転裁判風: 異議あり！フラッシュと音声
    if st.session_state.objection_active:
        st.session_state.objection_active = False
        st.markdown('<div class="flash-active"></div>', unsafe_allow_html=True)
        tts_html = """
        <script>
            if ('speechSynthesis' in window) {
                window.speechSynthesis.cancel();
                const utterance = new SpeechSynthesisUtterance("くらえ！");
                utterance.lang = "ja-JP";
                utterance.rate = 1.35;
                utterance.pitch = 1.15;
                window.speechSynthesis.speak(utterance);
            }
        </script>
        """
        st.components.v1.html(tts_html, height=0)
        st.markdown('<div class="objection-bubble">💥 くらえ！</div>', unsafe_allow_html=True)
        time.sleep(1.2)

    # 敵カウンターログトースト
    if st.session_state.enemy_counter_active:
        st.session_state.enemy_counter_active = False
        card = st.session_state.enemy_counter_card
        st.toast(f"⚠️ 相手の反撃: {card['name']} 発動！", icon="🚨")

    # 相手の感情と揺れ
    glow_color = {
        "happy": "rgba(46, 204, 113, 0.65)",
        "angry": "rgba(231, 76, 60, 0.65)",
        "panicked": "rgba(230, 126, 34, 0.8)",
        "neutral": sc["bg_glow"]
    }.get(st.session_state.emotion, sc["bg_glow"])
    shaking_class = "shake-effect" if st.session_state.emotion == "panicked" else ""
    
    # 音声読み上げ
    if st.session_state.history:
        last_entry = st.session_state.history[-1]
        if last_entry["role"] == "seller" and last_entry["text"] != st.session_state.last_played_log:
            st.session_state.last_played_log = last_entry["text"]
            speech_text = last_entry["text"].replace("👴", "").replace("🍡", "").replace("👨‍🔧", "").replace("👞", "").replace("👩‍💻", "").replace("🚀", "").replace("🦅", "").replace("👠", "").replace("🤖", "").replace("🏬", "")
            rate = 1.0
            if st.session_state.emotion == "panicked":
                rate = 1.3
            elif st.session_state.emotion == "angry":
                rate = 1.15
            tts_html = f"""
            <script>
                if ('speechSynthesis' in window) {{
                    window.speechSynthesis.cancel();
                    const utterance = new SpeechSynthesisUtterance("{speech_text}");
                    utterance.lang = "ja-JP";
                    utterance.rate = {rate};
                    window.speechSynthesis.speak(utterance);
                }}
            </script>
            """
            st.components.v1.html(tts_html, height=0)

    # 🎯 操作ガイドナビ
    if deal_possible:
        guide_text = "🎉 **【目標達成！】相手の心理防壁が崩れました！右側の「📝 M&A契約書に調印」を押して交渉を完了させてください！**"
    else:
        guide_text = "👉 **【あなたのターン】手札からカードを1枚選んで「使用する」を押してください！相手のリアクションと反撃が即座に始まります。**"
        
    st.markdown(f'<div class="guide-banner">{guide_text}</div>', unsafe_allow_html=True)

    # 1. 盤面ヘッダー行（対戦相手情報 ＆ ステータスダッシュボード）
    board_cols = st.columns([4, 6])
    
    with board_cols[0]:
        st.markdown(f"""
        <div class="president-card {shaking_class}" style="
            border-color: {sc['element_color']};
            box-shadow: 0 0 20px {glow_color};
            height: 110px;
        ">
            <img src="{st.session_state.avatar_url}" />
            <div style="text-align: left;">
                <div style="font-size: 1.1rem; font-weight:800;">{details['name']}</div>
                <div style="font-size: 0.8rem; color:{sc['element_color']}; font-weight:700;">{sc['company']}</div>
                <span style="
                    font-size: 0.72rem; 
                    background: rgba(255,255,255,0.08); 
                    padding: 2px 6px; 
                    border-radius: 4px; 
                    color:#8fa;
                ">
                    感情: {
                        {"neutral": "冷静", "happy": "好意的", "angry": "不信感", "panicked": "😱 動揺・ブレイク！"}.get(st.session_state.emotion, "普通")
                    }
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    with board_cols[1]:
        m_cols = st.columns(3)
        
        m_cols[0].metric(
            label="💵 現在の提示価格",
            value=f"{st.session_state.price}万円",
            delta=f"目標: {details['target_price']}万",
            delta_color="normal"
        )
        
        m_cols[1].metric(
            label="🛡️ 心理防壁 (目標0%)",
            value=f"{st.session_state.guard}%",
            delta=f"ラウンド: {st.session_state.turn}/6"
        )
        
        m_cols[2].metric(
            label="❤️ 診断士の信頼 (HP)",
            value=f"{st.session_state.hp}/100"
        )

    st.divider()

    # 2. 中段：交渉ログ ＆ 法廷記録（証拠品）
    mid_cols = st.columns([6, 4])
    
    with mid_cols[0]:
        st.markdown("#### 💬 交渉ログ（バトルの実況）")
        chat_html = '<div class="chat-box">'
        for m in st.session_state.history:
            if m["role"] == "seller":
                chat_html += f'<div class="msg-seller">👴 {details["name"]}: {m["text"]}</div>'
            elif m["role"] == "user":
                chat_html += f'<div class="msg-player">👤 あなた: {m["text"]}</div>'
            else:
                chat_html += f'<div class="msg-system">⚙️ {m["text"]}</div>'
        chat_html += '</div>'
        st.markdown(chat_html, unsafe_allow_html=True)
        
    with mid_cols[1]:
        st.markdown("#### 💼 法廷記録（集めた証拠品）")
        evidence_panel = '<div style="height: 160px; overflow-y: auto; background: rgba(0,0,0,0.2); padding: 10px; border-radius: 10px; border: 1px solid rgba(255,255,255,0.05); margin-bottom:10px;">'
        if not st.session_state.hints:
            evidence_panel += '<span style="color:#888; font-size:0.8rem;">現在、証拠品はありません。<br/>「調査（DD）」カードを使って、相手の隠しごとを暴いてください。</span>'
        else:
            for h in st.session_state.hints:
                evidence_panel += f"""
                <div class="evidence-box">
                    <strong>🚨 【証拠品】{h['title']}</strong><br/>
                    <span style="color:#ddd; font-size:0.75rem;">{h['desc']}</span>
                </div>
                """
        evidence_panel += '</div>'
        st.markdown(evidence_panel, unsafe_allow_html=True)
        
        # 調印ボタン
        st.button(
            "📝 M&A契約書に調印",
            key="sign_contract_btn",
            disabled=not deal_possible,
            type="primary",
            use_container_width=True,
            help="心理防壁が0%になると有効化。ディールを妥結させます。"
        )
        if st.session_state.get("sign_contract_btn"):
            st.session_state.play_sfx = "victory"
            st.session_state.step = 4 # リザルトへ
            st.rerun()

    st.divider()

    # 3. 下段：手札交渉カード（AIが生成した対話連動カード！）
    st.markdown("#### 🃏 あなたの手札（M&A交渉カード）")
    card_cols = st.columns(5)
    
    for idx, card in enumerate(st.session_state.hand):
        with card_cols[idx]:
            is_objection = card["type"] == "confront"
            has_evidence = len(st.session_state.hints) > 0
            
            card_class = "ma-card-playable" if not (is_objection and not has_evidence) else "ma-card-unplayable"
            
            border_color_override = ""
            if is_objection and has_evidence:
                border_color_override = "border-color: #ff3838; box-shadow: 0 0 12px rgba(255, 56, 56, 0.4);"
            elif card["type"] == "dd":
                border_color_override = "border-color: #388eff;"
                
            st.markdown(f"""
            <div class="ma-card {card_class}" style="{border_color_override}">
                <div>
                    <div class="card-title">{card['name']}</div>
                </div>
                <div class="card-desc">{card['desc']}</div>
            </div>
            """, unsafe_allow_html=True)
            
            btn_disabled = (is_objection and not has_evidence)
            btn_lbl = "使用する"
            btn_type = "secondary"
            if is_objection:
                if not has_evidence:
                    btn_lbl = "🔒 証拠品が必要"
                else:
                    btn_lbl = "💥 異議あり！"
                    btn_type = "primary"
            elif card["type"] == "dd":
                btn_lbl = "🔍 調査開始"
            
            # カード使用時の処理
            if st.button(btn_lbl, key=f"play_btn_{idx}", disabled=btn_disabled, use_container_width=True, type=btn_type):
                st.session_state.hand.pop(idx)
                
                # 動的パラメータの取得
                eff = card.get("effect", {})
                guard_dmg = eff.get("guard_damage", 15)
                hp_rest = eff.get("hp_restore", 0)
                price_chg = eff.get("price_change", 0)
                is_dd = eff.get("is_dd", False)
                is_confront = eff.get("is_confront", False)
                
                # サウンドエフェクトフラグの設定
                if is_confront:
                    st.session_state.play_sfx = "objection"
                else:
                    st.session_state.play_sfx = "card"
                
                # パラメータ適用
                st.session_state.guard = max(0, st.session_state.guard - guard_dmg)
                if hp_rest > 0:
                    st.session_state.hp = min(100, st.session_state.hp + hp_rest)
                
                st.session_state.price = max(0, st.session_state.price + price_chg)
                
                # 調査カード (DD)
                if is_dd:
                    dd_type = eff.get("dd_type", "financial")
                    evidence = details["dd_evidence"].get(dd_type, details["dd_evidence"]["financial"])
                    if not any(h["type"] == dd_type for h in st.session_state.hints):
                        st.session_state.hints.append({"type": dd_type, "title": evidence["title"], "desc": evidence["desc"]})
                
                # 異議あり (Confront)
                if is_confront:
                    st.session_state.objection_active = True
                    st.session_state.confronted.append("objection")
                
                # Geminiで会話生成 (カード名をそのまま渡すことで文脈に沿わせる)
                with st.spinner("対戦相手がリアクションを検討中..."):
                    player_action_msg = f"『{card['name']}』を使用！"
                    st.session_state.history.append({"role": "user", "text": player_action_msg})
                    
                    resp_text, emo = ge.generate_negotiation_dialog(
                        st.session_state.role,
                        st.session_state.selected_scenario_id,
                        card["name"],
                        st.session_state.history[:-1],
                        st.session_state.api_key
                    )
                    
                if is_confront:
                    resp_text = "💦💦 " + resp_text
                    st.session_state.emotion = "panicked"
                else:
                    st.session_state.emotion = emo
                    
                st.session_state.history.append({"role": "seller", "text": resp_text})
                
                # 1往復終了時に自動で敵反撃 ＆ ターン進行
                if st.session_state.guard > 0:
                    with st.spinner("相手チームが反撃を準備中..."):
                        enemy_card, enemy_msg = ge.play_enemy_counter(st.session_state.role, st.session_state.selected_scenario_id, st.session_state.api_key)
                        
                        # 敵のカウンターにHP減少効果があればダメージ効果音に変更
                        if enemy_card["effect"] == "dmg_hp":
                            st.session_state.play_sfx = "damage"
                        elif st.session_state.play_sfx != "objection":
                            st.session_state.play_sfx = "card"
                        
                        if enemy_card["effect"] == "heal_guard":
                            st.session_state.guard = min(100, st.session_state.guard + enemy_card["val"])
                        elif enemy_card["effect"] == "dmg_hp":
                            st.session_state.hp = max(0, st.session_state.hp - enemy_card["val"])
                        elif enemy_card["effect"] == "price_up":
                            st.session_state.price += enemy_card["val"]
                        elif enemy_card["effect"] == "price_down":
                            st.session_state.price = max(0, st.session_state.price - enemy_card["val"])
                            
                        st.session_state.history.append({"role": "system", "text": f"🚨 敵チームは『{enemy_card['name']}』を発動！"})
                        st.session_state.history.append({"role": "seller", "text": enemy_msg})
                        st.session_state.emotion = "angry"
                        
                    st.session_state.turn += 1
                    # 常に手札に5枚、会話文脈に沿って再ドロー！
                    draw_initial_hand(st.session_state.role)
                    st.session_state.enemy_counter_active = True
                    st.session_state.enemy_counter_card = enemy_card
                    st.session_state.enemy_counter_msg = enemy_msg
                else:
                    st.session_state.play_sfx = "victory"
                    st.toast("🎉 心理防壁が崩れました！契約書に調印できます！", icon="🤝")
                    
                st.rerun()

# ----------------- ステップ4: バトル結果 -----------------
elif st.session_state.step == 4:
    sc = ge.SCENARIOS[st.session_state.selected_scenario_id]
    details = sc["buyer_path"] if st.session_state.role == "buyer" else sc["seller_path"]
    
    hp_ok = st.session_state.hp > 0
    guard_ok = st.session_state.guard <= 0
    price_ok = st.session_state.price <= details["target_price"] if st.session_state.role == "buyer" else st.session_state.price >= details["target_price"]
    negotiation_success = hp_ok and guard_ok and price_ok
    dd_uncovered = "objection" in st.session_state.confronted
    
    st.markdown("### 🏆 交渉リザルト")
    
    res_cols = st.columns([1, 2, 1])
    with res_cols[1]:
        if not negotiation_success:
            st.markdown(f"""
            <div class="glass-panel" style="text-align: center; border: 2px solid #ff4d4d; box-shadow: 0 0 30px rgba(255, 77, 77, 0.4);">
                <h1 style="color: #ff4d4d; font-size: 3.2rem; margin-bottom: 10px;">DEAL BROKEN</h1>
                <p style="font-size: 1.15rem; color: #ffafaf; font-weight:700;">交渉失敗（破談）</p>
                <p style="font-size: 0.9rem; color: #ccc; text-align: left;">
                    【未達原因】:<br/>
                    - HP: {st.session_state.hp}% (0%で交渉決裂)<br/>
                    - 心理防壁: {st.session_state.guard}% (0%で合意可能)<br/>
                    - 最終価格: {st.session_state.price}万円 (目標: {details['target_price']}万円{"以下" if st.session_state.role=="buyer" else "以上"})
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.session_state.last_played_log != "deal_broken_speech":
                st.session_state.last_played_log = "deal_broken_speech"
                tts_html = """
                <script>
                    if ('speechSynthesis' in window) {
                        window.speechSynthesis.cancel();
                        const utterance = new SpeechSynthesisUtterance("交渉破断。M＆A契約を結ぶことはできませんでした。");
                        utterance.lang = "ja-JP";
                        window.speechSynthesis.speak(utterance);
                    }
                </script>
                """
                st.components.v1.html(tts_html, height=0)
                
        else:
            if not dd_uncovered:
                st.markdown(f"""
                <div class="glass-panel" style="text-align: center; border: 2px solid #e67e22; box-shadow: 0 0 30px rgba(230, 126, 34, 0.4);">
                    <h1 style="color: #e67e22; font-size: 3.2rem; margin-bottom: 10px;">BAD BUYOUT</h1>
                    <p style="font-size: 1.15rem; color: #ffafaf; font-weight:700;">成約完了...しかし！</p>
                    <p style="font-size: 0.95rem; color: #ddd; text-align: left; background:rgba(0,0,0,0.3); padding:10px; border-radius:8px;">
                        M&Aの合意書への調印を終えた直後、<b>相手が隠していた重大な事実が発覚</b>しました！<br/>
                        【未検出の裏の顔】: {details['hidden_defect']}<br/>
                        これにより、追加負債やリストラ問題により事業は大混乱に陥り、M&Aは事実上大失敗しました。
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
                if st.session_state.last_played_log != "bad_buyout_speech":
                    st.session_state.last_played_log = "bad_buyout_speech"
                    tts_html = """
                    <script>
                        if ('speechSynthesis' in window) {
                            window.speechSynthesis.cancel();
                            const utterance = new SpeechSynthesisUtterance("調印後に欺瞞が発覚しました。M＆Aは大失敗です。");
                            utterance.lang = "ja-JP";
                            window.speechSynthesis.speak(utterance);
                        }
                    </script>
                    """
                    st.components.v1.html(tts_html, height=0)
            else:
                st.markdown(f"""
                <div class="glass-panel" style="text-align: center; border: 2px solid #38ef7d; box-shadow: 0 0 30px rgba(56, 239, 125, 0.45);">
                    <h1 style="color: #38ef7d; font-size: 3.2rem; margin-bottom: 10px;">MEGA SUCCESS</h1>
                    <p style="font-size: 1.15rem; color: #a8ff78; font-weight:700;">交渉大成功！</p>
                    <p style="font-size: 0.95rem; color: #ddd; text-align: left; background:rgba(0,0,0,0.3); padding:10px; border-radius:8px;">
                        デューデリジェンスで完璧に相手の隠しごとを見抜き、「💥 異議あり！」で追い詰めて、目標を大幅にクリアする <b>{st.session_state.price}万円</b> で契約調印を完了しました！<br/>
                        従業員の雇用保障や簿外債務の清算条項も完璧に盛り込み、三方よしの最高なディールが成立しました！
                    </p>
                </div>
                """, unsafe_allow_html=True)
                st.balloons()
                
                if st.session_state.last_played_log != "success_speech":
                    st.session_state.last_played_log = "success_speech"
                    tts_html = """
                    <script>
                        if ('speechSynthesis' in window) {
                            window.speechSynthesis.cancel();
                            const utterance = new SpeechSynthesisUtterance("交渉大成功！相手の欺瞞を見抜き、完璧な条件でM＆Aを成立させました！");
                            utterance.lang = "ja-JP";
                            window.speechSynthesis.speak(utterance);
                        }
                    </script>
                    """
                    st.components.v1.html(tts_html, height=0)

    st.divider()
    
    # 診断士レビュー
    with st.spinner("伝説のM&A診断士がレビューを作成中..."):
        report = ge.generate_final_review(
            st.session_state.role,
            st.session_state.selected_scenario_id,
            st.session_state.price,
            st.session_state.hp,
            st.session_state.guard,
            st.session_state.history,
            st.session_state.api_key
        )
        st.markdown(report)
        
    st.divider()
    
    # リトライ
    bcols = st.columns([1, 2, 1])
    with bcols[1]:
        if st.button("🔄 タイトル画面に戻る", use_container_width=True, type="primary"):
            st.session_state.step = 1
            st.session_state.selected_scenario_id = None
            st.session_state.price = 0
            st.session_state.hp = 50
            st.session_state.guard = 100
            st.session_state.turn = 1
            st.session_state.hints = []
            st.session_state.confronted = []
            st.session_state.hand = []
            st.session_state.history = []
            st.session_state.emotion = "neutral"
            st.session_state.last_played_log = ""
            st.session_state.avatar_url = None
            st.session_state.objection_active = False
            st.session_state.enemy_counter_active = False
            st.session_state.enemy_counter_card = None
            st.session_state.enemy_counter_msg = ""
            st.session_state.play_sfx = "card"
            st.rerun()
