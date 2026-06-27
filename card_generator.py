import json
import random
import base64
from io import BytesIO
from google import genai
from google.genai import types
from PIL import Image

# 属性ごとのシンボルと色定義
ELEMENT_STYLES = {
    "Fire": {
        "name": "火",
        "icon": "🔥",
        "gradient": "linear-gradient(135deg, #ff416c, #ff4b2b)",
        "color": "#ff4b2b",
        "bg_glow": "rgba(255, 75, 43, 0.5)",
        "holo_color": "rgba(255, 75, 43, 0.15)"
    },
    "Water": {
        "name": "水",
        "icon": "💧",
        "gradient": "linear-gradient(135deg, #1fa2ff, #12d6df, #0066ff)",
        "color": "#0066ff",
        "bg_glow": "rgba(0, 102, 255, 0.5)",
        "holo_color": "rgba(18, 214, 223, 0.15)"
    },
    "Earth": {
        "name": "土",
        "icon": "🌿",
        "gradient": "linear-gradient(135deg, #11998e, #38ef7d)",
        "color": "#27ae60",
        "bg_glow": "rgba(39, 174, 96, 0.5)",
        "holo_color": "rgba(56, 239, 125, 0.15)"
    },
    "Wind": {
        "name": "風",
        "icon": "🌀",
        "gradient": "linear-gradient(135deg, #a8ff78, #78ffd6)",
        "color": "#2ecc71",
        "bg_glow": "rgba(46, 204, 113, 0.5)",
        "holo_color": "rgba(120, 255, 214, 0.15)"
    },
    "Light": {
        "name": "光",
        "icon": "✨",
        "gradient": "linear-gradient(135deg, #ffe259, #ffa751)",
        "color": "#f39c12",
        "bg_glow": "rgba(243, 156, 18, 0.5)",
        "holo_color": "rgba(255, 226, 89, 0.15)"
    },
    "Dark": {
        "name": "闇",
        "icon": "💀",
        "gradient": "linear-gradient(135deg, #6441a5, #2a0845)",
        "color": "#8e44ad",
        "bg_glow": "rgba(142, 68, 173, 0.5)",
        "holo_color": "rgba(100, 65, 165, 0.15)"
    }
}

# アートスタイル定義
ART_STYLES = {
    "Anime": {
        "name": "アニメ風",
        "prompt": "Japanese anime style card game illustration, cell-shaded, high quality anime art, colorful"
    },
    "Pixel Art": {
        "name": "ドット絵風",
        "prompt": "Retro 16-bit pixel art style, detailed pixel art character portrait, nostalgic game sprite look"
    },
    "3D Clay": {
        "name": "3Dクレイフィギュア風",
        "prompt": "Cute 3D clay figure model, miniature toy render, octane render style, soft plastic lighting, pastel background"
    },
    "Oil Painting": {
        "name": "クラシック油絵風",
        "prompt": "Classic dramatic oil painting, textured canvas brush strokes, epic fine art illustration, dark moody lighting"
    }
}

# デモ用フォールバックカード
MOCK_CARDS = [
    {
        "name": "ナノバナナ",
        "element": "Light",
        "hp": 290,
        "attack": 80,
        "defense": 20,
        "skill_name": "電脳皮スリップ",
        "skill_description": "高電圧のバナナの皮を足元に投げ、相手の攻撃力を1ターン無効化する。",
        "flavor_text": "極小サイズながら超高出力を誇る電脳バナナ。踏むとただでは済まない。",
        "image_url": None
    },
    {
        "name": "マグロ侍",
        "element": "Water",
        "hp": 320,
        "attack": 75,
        "defense": 25,
        "skill_name": "ワサビ二連斬り",
        "skill_description": "わさびの辛みで相手の目をくらませ、防御力を10無視して2ヒット攻撃する。",
        "flavor_text": "荒波を乗り越えし寿司の剣士。その刃は研ぎ澄まされ、シャリの結束は固い。",
        "image_url": None
    },
    {
        "name": "ゲーミング竜",
        "element": "Light",
        "hp": 400,
        "attack": 60,
        "defense": 40,
        "skill_name": "七色LEDフラッシュ",
        "skill_description": "七色に輝くまばゆい光を放ち、相手の攻撃力を2ターンの間半減させる。",
        "flavor_text": "メカニカルキーの硬質な翼を持つハイテク龍。打鍵音は雷鳴の如し。",
        "image_url": None
    },
    {
        "name": "焼き鳥の魔術師",
        "element": "Fire",
        "hp": 280,
        "attack": 85,
        "defense": 15,
        "skill_name": "秘伝のタレ爆破",
        "skill_description": "超高温のタレの奔流を浴びせ、相手に大ダメージを与え、火傷状態にする。",
        "flavor_text": "タレと塩の調和を追求する孤高の魔導士。串は彼の最強の杖である。",
        "image_url": None
    },
    {
        "name": "タピオカゴーレム",
        "element": "Earth",
        "hp": 480,
        "attack": 45,
        "defense": 48,
        "skill_name": "もちもちバリア",
        "skill_description": "全身をもちもちの盾に変え、3ターンの間、受けるすべてのダメージを半分にする。",
        "flavor_text": "甘いミルクティーの湖から現れた泥人形。驚異的な弾力で物理攻撃を無効化する。",
        "image_url": None
    }
]

def get_fallback_svg(element: str, name: str) -> str:
    """画像生成が失敗したとき、またはAPIキーが無いときにカードに表示する美しいSVG画像を生成する"""
    style = ELEMENT_STYLES.get(element, ELEMENT_STYLES["Light"])
    grad_id = f"grad_{element}"
    emoji = style["icon"]
    color = style["color"]
    
    svg = f"""
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300" width="100%" height="100%">
        <defs>
            <linearGradient id="{grad_id}" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:{color};stop-opacity:0.2" />
                <stop offset="100%" style="stop-color:#1e1e24;stop-opacity:1" />
            </linearGradient>
        </defs>
        <rect width="300" height="300" fill="url(#{grad_id})" />
        <circle cx="150" cy="150" r="80" fill="#1e1e24" stroke="{color}" stroke-width="2" />
        <text x="150" y="170" font-family="'Outfit', 'Inter', sans-serif" font-size="70" text-anchor="middle">{emoji}</text>
        <text x="150" y="270" font-family="'Inter', sans-serif" font-size="14" fill="#a0a0a0" text-anchor="middle" letter-spacing="2">READY TO FIGHT</text>
    </svg>
    """
    b64 = base64.b64encode(svg.encode('utf-8')).decode('utf-8')
    return f"data:image/svg+xml;base64,{b64}"

def get_base64_image(image_bytes: bytes) -> str:
    """画像バイトデータをHTMLで表示可能なbase64文字列に変換する"""
    b64 = base64.b64encode(image_bytes).decode('utf-8')
    return f"data:image/png;base64,{b64}"

def generate_card_data(prompt: str, api_key: str = None) -> dict:
    """Gemini APIを使用して、入力されたテキストからカードのステータス（JSON）を設計する"""
    # 特定のお題「nano-banana」「ナノバナナ」に対する特別イースターエッグ
    is_banana = "banana" in prompt.lower() or "バナナ" in prompt
    
    if not api_key:
        if is_banana:
            return MOCK_CARDS[0].copy()
        card = random.choice(MOCK_CARDS[1:]).copy()
        card["name"] = prompt[:10] + "（デモ）" if len(prompt) > 0 else card["name"]
        return card
        
    try:
        client = genai.Client(api_key=api_key)
        
        system_prompt = """
        あなたは最高に面白いカードゲームの開発者です。ユーザーがお題（テキスト）を入力するので、そのお題に基づいたオリジナルのカードのステータスを設計してください。
        
        以下のJSON形式で必ず応答してください。
        
        形式：
        {
          "name": "カード名（お題をキャッチーにしたもの、最大10文字）",
          "element": "属性。Fire, Water, Earth, Wind, Light, Dark のいずれか1つ",
          "hp": 100〜500の範囲の整数,
          "attack": 10〜100の範囲の整数,
          "defense": 5〜50の範囲の整数,
          "skill_name": "スキルの名前（最大8文字）",
          "skill_description": "スキルの具体的な効果説明（日本語で30文字以内）",
          "flavor_text": "キャラクターの設定や背景ストーリー（日本語で40文字以内）"
        }
        """
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=f"お題: {prompt}",
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
            )
        )
        
        card_data = json.loads(response.text)
        # バリデーションと補正
        if card_data.get("element") not in ELEMENT_STYLES:
            card_data["element"] = random.choice(list(ELEMENT_STYLES.keys()))
        card_data["hp"] = max(100, min(500, int(card_data.get("hp", 300))))
        card_data["attack"] = max(10, min(100, int(card_data.get("attack", 50))))
        card_data["defense"] = max(5, min(50, int(card_data.get("defense", 20))))
        
        return card_data
        
    except Exception as e:
        if is_banana:
            return MOCK_CARDS[0].copy()
        fallback = random.choice(MOCK_CARDS[1:]).copy()
        fallback["name"] = f"{prompt[:6]}（エラー復帰）" if prompt else fallback["name"]
        return fallback

def generate_card_image(prompt: str, element: str, style_key: str = "Anime", api_key: str = None) -> str:
    """Imagen 3 APIを使用して、指定されたスタイルでカードのイラストを生成する。失敗時は美しいSVGを返す"""
    if not api_key:
        return get_fallback_svg(element, prompt)
        
    try:
        client = genai.Client(api_key=api_key)
        
        style_prompt = ART_STYLES.get(style_key, ART_STYLES["Anime"])["prompt"]
        
        element_hint = {
            "Fire": "burning flames aura, volcanic background, crimson lighting",
            "Water": "deep water ripples, ocean splash, blue magical energy",
            "Earth": "ancient trees, glowing magical crystals, earth magic green theme",
            "Wind": "swirling sky winds, storm clouds, green and white wind energy",
            "Light": "divine golden rays, celestial background, bright halo lighting",
            "Dark": "purple shadows, dark smoke fog, mysterious obsidian colors"
        }.get(element, "")
        
        image_prompt = (
            f"{style_prompt}. A portrait of {prompt} as a fantasy character. "
            f"Centered composition, high detail, masterpiece card art, {element_hint}."
        )
        
        response = client.models.generate_images(
            model='imagen-3.0-generate-002',
            prompt=image_prompt,
            config=types.GenerateImagesConfig(
                number_of_images=1,
                aspect_ratio="1:1",
                output_mime_type="image/png"
            )
        )
        
        if response.generated_images:
            image_bytes = response.generated_images[0].image.image_bytes
            return get_base64_image(image_bytes)
            
    except Exception as e:
        pass
        
    return get_fallback_svg(element, prompt)

def get_card_html(card: dict) -> str:
    """3Dホログラフィック・シマー効果を含む、究極にプレミアムなカードHTMLコードを生成する"""
    element = card.get("element", "Light")
    style = ELEMENT_STYLES.get(element, ELEMENT_STYLES["Light"])
    
    img_src = card.get("image_url") or get_fallback_svg(element, card.get("name", "Card"))
    
    # 3D Tiltと虹色シマー（キラキラ）のためのインラインCSS
    html = f"""
    <!-- キラキラ光るホログラフィックカードコンテナ -->
    <div class="holo-card" style="
        position: relative;
        background: rgba(18, 15, 30, 0.75);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 2px solid {style['color']};
        border-radius: 20px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5), 0 0 20px {style['bg_glow']};
        width: 100%;
        max-width: 320px;
        padding: 18px;
        margin: auto;
        color: #ffffff;
        font-family: 'Outfit', 'Noto Sans JP', sans-serif;
        transform-style: preserve-3d;
        perspective: 1000px;
        transition: transform 0.4s cubic-bezier(0.25, 1, 0.5, 1), box-shadow 0.4s ease;
        overflow: hidden;
    ">
        <!-- 虹色のホログラフィックシマーレイヤー -->
        <div style="
            position: absolute;
            top: 0; left: 0; right: 0; bottom: 0;
            background: linear-gradient(125deg, 
                rgba(255,255,255,0) 0%, 
                {style['holo_color']} 30%, 
                rgba(255, 255, 255, 0.15) 50%, 
                {style['holo_color']} 70%, 
                rgba(255,255,255,0) 100%);
            background-size: 200% 200%;
            animation: holoShimmer 5s infinite linear;
            pointer-events: none;
            z-index: 3;
            mix-blend-mode: color-dodge;
            opacity: 0.85;
        "></div>

        <!-- 属性マークとステータス -->
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; position: relative; z-index: 4;">
            <span style="
                background: {style['gradient']};
                padding: 4px 10px;
                border-radius: 30px;
                font-size: 0.8rem;
                font-weight: 700;
                letter-spacing: 1px;
                box-shadow: 0 0 10px {style['bg_glow']};
            ">
                {style['icon']} {style['name']}
            </span>
            <span style="font-weight: 800; font-size: 1.1rem; color: #ff5e57; text-shadow: 0 0 8px rgba(255, 94, 87, 0.4);">
                HP {card.get('hp', 100)}
            </span>
        </div>
        
        <!-- カード画像フレーム -->
        <div style="
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid rgba(255, 255, 255, 0.15);
            background: #111;
            aspect-ratio: 1;
            width: 100%;
            margin-bottom: 12px;
            box-shadow: inset 0 0 20px rgba(0, 0, 0, 0.9);
            position: relative;
            z-index: 4;
        ">
            <img src="{img_src}" style="width: 100%; height: 100%; object-fit: cover;" />
        </div>
        
        <!-- キャラクター名 -->
        <h3 style="
            margin: 0 0 5px 0;
            font-size: 1.3rem;
            font-weight: 800;
            text-align: center;
            letter-spacing: 1px;
            text-shadow: 0 0 10px {style['bg_glow']};
            position: relative;
            z-index: 4;
        ">{card.get('name', '名無しのモンスター')}</h3>
        
        <!-- ステータスグリッド -->
        <div style="
            display: flex; 
            justify-content: space-around; 
            background: rgba(5, 2, 10, 0.6); 
            border-radius: 10px; 
            padding: 6px; 
            margin-bottom: 12px;
            font-size: 0.85rem;
            border: 1px solid rgba(255,255,255,0.08);
            position: relative;
            z-index: 4;
        ">
            <div style="text-align: center; width: 45%;">
                <span style="color: #aaa; display: block; font-size: 0.7rem; font-weight: 700;">ATTACK</span>
                <span style="font-weight: 800; color: #fffa65; font-size: 1.05rem;">⚔️ {card.get('attack', 10)}</span>
            </div>
            <div style="border-left: 1px solid rgba(255,255,255,0.12); height: 25px; align-self: center;"></div>
            <div style="text-align: center; width: 45%;">
                <span style="color: #aaa; display: block; font-size: 0.7rem; font-weight: 700;">DEFENSE</span>
                <span style="font-weight: 800; color: #18dcff; font-size: 1.05rem;">🛡️ {card.get('defense', 5)}</span>
            </div>
        </div>
        
        <!-- 特殊スキル -->
        <div style="
            background: rgba(255, 255, 255, 0.04); 
            border-left: 3px solid {style['color']};
            border-radius: 0 8px 8px 0; 
            padding: 8px; 
            margin-bottom: 12px;
            font-size: 0.8rem;
            position: relative;
            z-index: 4;
            box-shadow: 0 4px 10px rgba(0,0,0,0.1);
        ">
            <strong style="color: #ffffff; display: block; margin-bottom: 2px;">⚡ {card.get('skill_name', 'スキルなし')}</strong>
            <span style="color: #ddd; line-height: 1.3;">{card.get('skill_description', '効果なし')}</span>
        </div>
        
        <!-- フレーバーテキスト -->
        <p style="
            margin: 0;
            font-size: 0.75rem;
            color: #8fa;
            opacity: 0.75;
            font-style: italic;
            text-align: center;
            line-height: 1.35;
            position: relative;
            z-index: 4;
        ">
            "{card.get('flavor_text', '')}"
        </p>
    </div>
    
    <!-- カード専用のCSSスタイル宣言（1回のみロードされる） -->
    <style>
        @keyframes holoShimmer {{
            0% {{ background-position: 0% 50%; }}
            50% {{ background-position: 100% 50%; }}
            100% {{ background-position: 0% 50%; }}
        }}
        .holo-card:hover {{
            transform: translateY(-10px) rotateX(6deg) rotateY(-6deg) !important;
            box-shadow: 0 25px 50px rgba(0, 0, 0, 0.7), 0 0 25px {style['bg_glow']} !important;
        }}
    </style>
    """
    return html
