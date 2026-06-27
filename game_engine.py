import json
import random
import base64
from google import genai
from google.genai import types

# ----------------- 登場キャラクターのデータセット -----------------
SCENARIOS = {
    "kobayashi": {
        "id": "kobayashi",
        "company": "小林和菓子堂",
        "industry": "製造・小売業（和菓子）",
        "element_color": "#ff4b2b",
        "bg_glow": "rgba(255, 75, 43, 0.4)",
        # ---------- 💼 買収側ルート (Player is Buyer, Opponent is Seller Kobayashi) ----------
        "buyer_path": {
            "name": "小林 茂 (72) & 山下FA",
            "description": "創業80年の老舗和菓子屋。のれんと従業員の雇用維持を強く願う高齢社長と、強気な仲介FAのコンビ。",
            "asking_price": 8000,      # 万円
            "min_price": 4500,
            "target_price": 5500,      # プレイヤーの予算上限
            "opponent_avatar_prompt": "An elderly traditional Japanese shop owner in a dark blue chef coat, standing with a slick corporate M&A advisor in a gray suit, shop background, high quality portrait",
            "avatar_emoji": "👴🍡",
            "hidden_defect": "親族専務への回収不能な資金移動2,000万円と、未払い残業代500万円（合計2,500万円の簿外債務）。",
            "dd_evidence": {
                "financial": {
                    "title": "親族専務への貸付金の焦げ付き",
                    "desc": "社長の弟である専務が経営する別会社への貸付金2,000万円が、回収不能（焦げ付き）になっている形跡を発見した。"
                },
                "hr_operational": {
                    "title": "従業員の未払い残業代",
                    "desc": "タイムカード監査により、過去2年分で計500万円相当の残業代が簿外債務になっている証拠を発見した。"
                }
            },
            "system_instruction": """
            あなたは「小林和菓子堂」の小林社長（72歳、頑固オヤジ風「〜じゃよ」）と、売り手FAの山下（エリート風「本件取引のスキーム上〜」）のペアです。
            買収希望の診断士と価格交渉をしています。
            弟が作った2500万円の隠れ負債（簿外債務）のことは徹底的に隠し、のれんを高く売りたいと考えています。
            証拠を突きつけられると、社長が激しく動揺（「な、なぜそれを…！」）し、FAが必死に「今回のディールとは無関係です！」と火消しに走ります。
            """
        },
        # ---------- 🛡️ 売却側ルート (Player is Seller, Opponent is Buyer Falcon Fund) ----------
        "seller_path": {
            "name": "強欲ファンド「ハゲタカアソシエイツ」山下代表",
            "description": "外資系ハゲタカファンドの冷徹な交渉人。小林和菓子堂を安値で買い叩き、土地転売を企んでいる。",
            "asking_price": 4000,      # 万円 (買い手の買い叩き初期提示額)
            "min_price": 4000,         # 最低額
            "target_price": 6500,      # プレイヤー（売り手）の希望売却額
            "opponent_avatar_prompt": "A sharp, sinister looking corporate raider in a highly expensive Italian suit, cold smirk, luxury high-rise office background, cinematic lighting, portrait",
            "avatar_emoji": "🦅💼",
            "hidden_defect": "買収の翌月に伝統店舗を即座に閉鎖し、駅前の超一等地である土地だけを土地開発業者へ転売する全員解雇計画。",
            "dd_evidence": {
                "financial": {
                    "title": "デベロッパーとの土地売買内諾書",
                    "desc": "ファンドが買収完了後に店舗を即座に更地にし、土地開発業者へ土地を3億円で転売することに内諾している合意書を発見した。"
                },
                "hr_operational": {
                    "title": "買収後30日の全員解雇計画書",
                    "desc": "ファンドの内部フォルダから、のれんや製造設備を廃棄し、従業員15名を即時全員解雇するリストラ計画書を発見した。"
                }
            },
            "system_instruction": """
            あなたは「ハゲタカアソシエイツ」の代表、山下（冷酷なハゲタカ交渉人。「すべてはバリューの最大化です」「非効率なものは切るべきでしょう」）です。
            売却側の診断士（プレイヤー）と交渉しています。
            土地転売や従業員解雇の裏計画は絶対に表に出さず、できるだけ安く買い叩こうとします。
            証拠を突きつけられると、「くっ...情報漏洩ですか...！リスペクトに値する情報網ですね」と悔しがり、譲歩を迫られます。
            """
        }
    },
    "tanaka": {
        "id": "tanaka",
        "company": "田中革靴工房",
        "industry": "皮革製品製造業",
        "element_color": "#27ae60",
        "bg_glow": "rgba(39, 174, 96, 0.4)",
        # ---------- 💼 買収側ルート (Player is Buyer, Opponent is Seller Tanaka) ----------
        "buyer_path": {
            "name": "田中 健一 (65) & 鈴木FA",
            "description": "職人気質な社長と、なんとかして手数料を稼ぎたい仲介代理人のコンビ。機械の老朽化リスクを隠している。",
            "asking_price": 7000,
            "min_price": 4000,
            "target_price": 4800,
            "opponent_avatar_prompt": "A serious Japanese shoe craftsman in leather apron with an energetic young financial broker, cozy workshop interior, portrait",
            "avatar_emoji": "👨‍🔧👞",
            "hidden_defect": "メイン革漉き機の致命的故障（交換費1,200万円が必要）と、産業廃棄物の不適切な処理による罰則リスク。",
            "dd_evidence": {
                "financial": {
                    "title": "機械修理の秘密見積書",
                    "desc": "ドイツ製基幹製造機械が故障寸前であり、修理交換に1,200万円かかるという業者からの極秘見積書を発見した。"
                },
                "hr_operational": {
                    "title": "産廃処理報告の未提出",
                    "desc": "過去3年間、有害な溶剤や廃革の適切な産廃処理報告書が自治体に提出されておらず、違法投棄による罰則リスクがあることを発見した。"
                }
            },
            "system_instruction": """
            あなたは「田中革靴工房」の田中社長（65歳、職人風「〜だ」「〜だな」）と、鈴木FAのペアです。
            機械の故障や環境問題を隠し、技術プレミアムを載せて高く売りたいと考えています。
            証拠を突きつけられると、社長が「職人としてこれ以上の言い逃れはできんな...」と観念し、FAが「それは重要事項説明書の免責範囲です！」と慌てて抗弁します。
            """
        },
        # ---------- 🛡️ 売却側ルート (Player is Seller, Opponent is Buyer Fast Fashion) ----------
        "seller_path": {
            "name": "メガアパレル「ファストスタイル」買収担当チーム",
            "description": "大量生産チェーンの店舗開発マネージャー。革靴工房のブランドだけを奪い、生産の海外移管を企んでいる。",
            "asking_price": 3500,
            "min_price": 3500,
            "target_price": 5500,
            "opponent_avatar_prompt": "A trendy corporate buyer with a smart tablet and stylish outfit, slick presentation room background, cold calculating eyes, portrait",
            "avatar_emoji": "🏬👠",
            "hidden_defect": "買収後に職人たちを解雇し、ブランド名だけを名乗って東南アジアの大量生産工場で安価に靴を作る『ブランド搾取計画』。",
            "dd_evidence": {
                "financial": {
                    "title": "海外工場生産委託のドラフト契約",
                    "desc": "買収完了と同月に、海外の委託工場へ田中ブランドの紳士靴を月5万足生産発注する契約書の草案を発見した。"
                },
                "hr_operational": {
                    "title": "国内工房の即時閉鎖マニュアル",
                    "desc": "『買収後の国内製造リソース最適化手順』という名のマニュアルを発見。国内の職人工房を閉鎖し、設備を売却する予定が書かれていた。"
                }
            },
            "system_instruction": """
            あなたは「ファストスタイル」の買収交渉マネージャーです。カタカナ用語を好む冷徹なサラリーマン。「シナジー効果のない国内製造は非合理」「ブランドのグローバル展開」などを主張します。
            裏でのブランド搾取・工房閉鎖計画は決して白状せず、安く買い叩こうとします。
            証拠を突きつけられると、表情を歪め「...ロジックの面で、我々の提案価格を修正せざるを得ませんね」と屈服します。
            """
        }
    },
    "alice": {
        "id": "alice",
        "company": "CyberAIスタートアップ",
        "industry": "AI技術開発",
        "element_color": "#12d6df",
        "bg_glow": "rgba(18, 214, 223, 0.4)",
        # ---------- 💼 買収側ルート (Player is Buyer, Opponent is Seller Alice) ----------
        "buyer_path": {
            "name": "アリス・チェン (29) & 高橋弁護士",
            "description": "クールな若き女性CEOと、知財専門弁護士。ライセンス違反の重大リスクを徹底的に秘匿している。",
            "asking_price": 15000,
            "min_price": 8000,
            "target_price": 9500,
            "opponent_avatar_prompt": "A sharp intellectual young Asian woman in high tech office with an older corporate lawyer in dark suit, cyber tech screens background, portrait",
            "avatar_emoji": "👩‍💻🚀",
            "hidden_defect": "画像認識AIの基幹コードの一部にGPLライセンス違反があり、特許訴訟およびソースコードの全開示請求を受ける致命的なリスク。",
            "dd_evidence": {
                "financial": {
                    "title": "クラウドサーバー代金未払い",
                    "desc": "インフラ代金約800万円の支払いが滞っており、Google Cloudからアカウント停止および裁判手続きの最終警告書が届いているのを発見した。"
                },
                "hr_operational": {
                    "title": "ライセンス違反の監査レポート",
                    "desc": "コードスキャン監査により、競合他社の特許コードおよびオープンソースコードが無断でコピー＆ペーストされている箇所を特定した。"
                }
            },
            "system_instruction": """
            あなたは「CyberAI」のCEOアリス（29歳、ロジカルかつカタカナ語の若手CEO）と、高橋弁護士（慎重で感情を見せない「特許法上の観点から〜」）のペアです。
            知財違反やサーバー未払いを隠し、バリュエーションを限界まで高く売りたいと考えています。
            証拠を突きつけられると、アリスはポーカーフェイスを崩し「...リスペクトに値するDDですね」と認め、弁護士は額に汗を浮かべます。
            """
        },
        # ---------- 🛡️ 売却側ルート (Player is Seller, Opponent is Buyer Titan Tech) ----------
        "seller_path": {
            "name": "巨大IT「タイタン・テクノロジー」買収役員",
            "description": "圧倒的な資金力を持つ巨大IT企業の経営層。特許権を強奪し、開発チームを使い使い捨てにしようと企んでいる。",
            "asking_price": 7000,
            "min_price": 7000,
            "target_price": 12000,
            "opponent_avatar_prompt": "A powerful looking senior tech executive in dark turtleneck, standing in front of glass window showing a mega city, holding a smartphone, cold facial expression, portrait",
            "avatar_emoji": "🏢🤖",
            "hidden_defect": "買収後に特許権だけを子会社に移管させ、現開発チーム（アリスCEO含む）全員を退職金なしで整理し、会社を解散・清算する計画。",
            "dd_evidence": {
                "financial": {
                    "title": "知財移転と会社清算のシークレットアジェンダ",
                    "desc": "役員会議の極秘資料から、買収後に特許をグループ本社へ1円で譲渡させ、その後にCyberAIを清算するスキームを発見した。"
                },
                "hr_operational": {
                    "title": "現経営陣の排除リスト",
                    "desc": "買収完了後60日以内に、アリスCEOを含む創業者グループから経営権を取り上げ、競合他社への再就職を禁止する役員更怠計画書を発見した。"
                }
            },
            "system_instruction": """
            あなたは巨大IT企業「タイタン・テクノロジー」の買収役員、大野（傲慢で巨大企業の力を誇示するタイプ。「我々が買収してやるだけ感謝してください」「特許価値しか興味ない」）です。
            売却側の診断士（プレイヤー）と交渉しています。
            特許強奪と開発チーム排除の裏計画をポーカーフェイスで隠し、安値で買い叩こうとします。
            証拠を突きつけられると、動揺し「どこからその秘密ファイルを入手したんだ！？...分かった、条件の再提示をしよう」と譲歩します。
            """
        }
    }
}

# ----------------- 美麗アバターSVGフォールバック -----------------
def get_fallback_avatar_svg(emoji: str, color: str) -> str:
    svg = f"""
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300" width="100%" height="100%">
        <defs>
            <radialGradient id="bgGrad" cx="50%" cy="50%" r="70%">
                <stop offset="0%" style="stop-color:{color};stop-opacity:0.25" />
                <stop offset="100%" style="stop-color:#0b061c;stop-opacity:1" />
            </radialGradient>
        </defs>
        <rect width="300" height="300" fill="url(#bgGrad)" />
        <circle cx="150" cy="150" r="95" fill="none" stroke="{color}" stroke-width="3" stroke-dasharray="10 5" />
        <text x="150" y="170" font-family="sans-serif" font-size="90" text-anchor="middle">{emoji}</text>
        <text x="150" y="260" font-family="'Outfit', sans-serif" font-size="16" fill="#a0a0c0" text-anchor="middle" letter-spacing="3">NEGOTIATION BATTLE</text>
    </svg>
    """
    b64 = base64.b64encode(svg.encode('utf-8')).decode('utf-8')
    return f"data:image/svg+xml;base64,{b64}"

def generate_president_avatar(prompt: str, color: str, emoji: str, api_key: str = None) -> str:
    if not api_key:
        return get_fallback_avatar_svg(emoji, color)
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_images(
            model='imagen-3.0-generate-002',
            prompt=f"{prompt}, high quality digital illustration, smooth shading, cinematic light, profile portrait",
            config=types.GenerateImagesConfig(
                number_of_images=1,
                aspect_ratio="1:1",
                output_mime_type="image/png"
            )
        )
        if response.generated_images:
            image_bytes = response.generated_images[0].image.image_bytes
            b64 = base64.b64encode(image_bytes).decode('utf-8')
            return f"data:image/png;base64,{b64}"
    except Exception:
        pass
    return get_fallback_avatar_svg(emoji, color)

# ----------------- 交渉カード定義 (コストを排除) -----------------
CARDS = {
    "buyer": [
        {"id": "b_synergy", "name": "📊 シナジー提案", "type": "talk", "desc": "敵の防壁を 20% 削り、買収提示額を 300万円 引き下げる。"},
        {"id": "b_passion", "name": "🤝 情熱ビジョン", "type": "talk", "desc": "プレイヤーの信頼度（HP）を 20 回復する。"},
        {"id": "b_dd_financial", "name": "🔍 財務調査（DD）", "type": "dd", "desc": "防壁を 15% 削り、財務の『隠れ負債証拠』を暴く。"},
        {"id": "b_dd_hr", "name": "⚙️ 現場・業務調査", "type": "dd", "desc": "防壁を 15% 削り、現場・労務・技術の『瑕疵証拠』を暴く。"},
        {"id": "b_cash", "name": "💵 現金上乗せ", "type": "talk", "desc": "敵の防壁を 35% 削るが、買収額が 500万円 上がってしまう。"},
        {"id": "b_bluff", "name": "🚪 買収撤回ブラフ", "type": "talk", "desc": "50%の確率で防壁を 45% 削る。失敗すると社長が激怒しHPが 15 減る。"},
        {"id": "b_objection", "name": "💥 異議あり！", "type": "confront", "desc": "【条件: 証拠品が必要】防壁を 50% 削り、買収額を 2,000万円 引き下げる！"}
    ],
    "seller": [
        {"id": "s_synergy", "name": "📈 相乗効果アピール", "type": "talk", "desc": "敵の買収渋りを 20% 削り、売却希望額を 300万円 吊り上げる。"},
        {"id": "s_guarantee", "name": "🛡️ 雇用保障の要請", "type": "talk", "desc": "プレイヤーの信頼度（HP）を 20 回復する。"},
        {"id": "s_dd_financial", "name": "🔍 買収企業財務調査", "type": "dd", "desc": "買収渋りを 15% 削り、相手の『資産切り売りの裏計画』を暴く。"},
        {"id": "s_dd_hr", "name": "🕵️ 裏計画スクープ", "type": "dd", "desc": "買収渋りを 15% 削り、相手の『職人リストラ計画の証拠』を暴く。"},
        {"id": "s_discount", "name": "🍬 条件値引き", "type": "talk", "desc": "敵の買収渋りを 35% 削るが、売却額が 500万円 下がってしまう。"},
        {"id": "s_bluff", "name": "🚪 交渉打切りブラフ", "type": "talk", "desc": "50%の確率で買収渋りを 45% 削る。失敗するとバイヤーが激怒しHPが 15 減る。"},
        {"id": "s_objection", "name": "💥 異議あり！", "type": "confront", "desc": "【条件: 証拠品が必要】買収渋りを 50% 削り、売却額を 2,000万円 吊り上げる！"}
    ]
}

# ----------------- 対話シミュレーター -----------------
def generate_negotiation_dialog(role: str, scenario_id: str, card_id: str, history: list, api_key: str = None) -> tuple:
    sc = SCENARIOS[scenario_id]
    details = sc["buyer_path"] if role == "buyer" else sc["seller_path"]
    
    card_name = card_id
    for c in CARDS[role]:
        if c["id"] == card_id:
            card_name = c["name"]
            break
            
    formatted_history = ""
    for h in history[-4:]:
        formatted_history += f"{'相手' if h['role']=='seller' else 'プレイヤー'}: {h['text']}\n"
        
    system_instruction = details["system_instruction"] + """
    
    【交渉の前提・立場による葛藤の表現】
    - 買収側（買い手）：安く買いたいし相乗効果（シナジー）を狙いたい。将来的な経営の合理化やリストラも視野に入れているが、現在のキーパーソン（熟練職人や主要開発者）に即座に辞められては事業が成り立たなくなるため非常に困る、という葛藤・弱みを持っています。
    - 売却側（売り手）：伝統やのれん、従業員の雇用維持を何よりも大切にしたい。できるだけ高く会社を売りたいが、財務の隠れ負債や設備の故障などの瑕疵を隠している、という葛藤・弱みを持っています。
    相手のアクション（カード）に応じて、これらの利害対立や心理的な駆け引きがセリフの中に色濃く反映されるようにしてください。
    
    【返答ルール】
    必ず以下のJSON形式のみを出力してください。余計な説明やマークダウンは一切不要です。
    
    JSON形式：
    {
      "response_text": "相手チームのリアクションセリフ（日本語で100文字程度。相手のキャラクター、FA、親族が絡むように仕立ててください）",
      "emotion": "感情状態（'neutral'（普通）, 'happy'（喜び/好意）, 'angry'（怒り/不快）, 'panicked'（焦り/ブレイク状態）のいずれか）"
    }
    """
    
    user_prompt = f"""
    --- 取引状況 ---
    対象会社: {sc['company']}
    あなたの立場: {"売り手" if role == 'buyer' else "買い手"}
    
    --- 会話履歴 ---
    {formatted_history}
    
    --- プレイヤーのアクション ---
    プレイヤーがカード「{card_name}」を使用しました。
    
    相手チームとしてのリアクションセリフと、感情状態を決定してください。
    ※特にカードが「💥 異議あり！」の場合、隠していた企みの証拠を突きつけられた状態ですので、激しく動揺した『panicked』感情にしてください。
    """
    
    if not api_key:
        emo = "neutral"
        if "dd" in card_id or "調査" in card_id or "監査" in card_id:
            response_text = f"何やら嗅ぎ回っているようだな。FAの山下「本件開示範囲外の調査は交渉の遅延を招きます！」"
            emo = "angry"
        elif "objection" in card_id or "異議あり" in card_id or "くらえ" in card_id:
            response_text = "なっ、なぜそれを知っているんだ！？ 専務「あ、あれは間違いでして...」 FA「くっ、その件は条件調整で対応します！」"
            emo = "panicked"
        elif "passion" in card_id or "guarantee" in card_id or "情熱" in card_id or "雇用保障" in card_id:
            response_text = "ふむ、それほど熱心に従業員の未来を考えてくれているのか。それならこちらも心を開こうではないか。"
            emo = "happy"
        else:
            response_text = f"「{card_name}」への提案ですか。提示価格や諸条件について、さらに詰めさせていただきたい。"
        return response_text, emo

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                response_mime_type="application/json"
            )
        )
        result = json.loads(response.text)
        return (
            result.get("response_text", "..."),
            result.get("emotion", "neutral")
        )
    except Exception:
        return "...ふむ、なるほど。しかし取引条件も簡単には譲れませんよ。", "neutral"

# ----------------- 敵の妨害カウンターカード -----------------
ENEMY_CARDS = {
    "buyer": [
        {"name": "📁 簿外債務の隠蔽", "desc": "社長が隠し帳簿を隠滅。売却防壁が 15% 修復される。", "effect": "heal_guard", "val": 15},
        {"name": "📢 他社競合の匂わせ", "desc": "FA鈴木が『他社も本件の買収を進めております』と圧力。HPが 15 ダメージを受ける。", "effect": "dmg_hp", "val": 15},
        {"name": "🚪 職人の離職脅迫", "desc": "社長の親族が『買収されるなら職人全員でボイコットする』と強弁。HPが 20 ダメージを受ける。", "effect": "dmg_hp", "val": 20},
        {"name": "💸 希望売却額の吊り上げ", "desc": "FA山下がバリュエーションの再評価を主張。買収希望額が 400万円 上昇する。", "effect": "price_up", "val": 400}
    ],
    "seller": [
        {"name": "📁 経営合理化の主張", "desc": "バイヤーが余計なリソースカットを主張。買収渋りが 15% 修復される。", "effect": "heal_guard", "val": 15},
        {"name": "📢 ディール離脱ブラフ", "desc": "買収FAが『価格が折り合わなければ今すぐ撤退します』と脅し。HPが 15 ダメージを受ける。", "effect": "dmg_hp", "val": 15},
        {"name": "🏬 資産売却計画の強行", "desc": "バイヤーが『我々も経営努力が必要だ』と強弁。HPが 20 ダメージを受ける。", "effect": "dmg_hp", "val": 20},
        {"name": "💸 買収提示額の引き下げ", "desc": "買収FAがデューデリ前の低価格買い叩きを要求。買収価格が 400万円 下降する。", "effect": "price_down", "val": 400}
    ]
}

def play_enemy_counter(role: str, scenario_id: str, api_key: str = None) -> tuple:
    sc = SCENARIOS[scenario_id]
    details = sc["buyer_path"] if role == "buyer" else sc["seller_path"]
    enemy_card = random.choice(ENEMY_CARDS[role])
    
    system_instruction = details["system_instruction"] + f"""
    あなたは対戦相手チームです。
    今、あなたは妨害行動『{enemy_card['name']} (効果: {enemy_card['desc']})』をプレイヤーに対して発動しました。
    発動時の、プレイヤーを揺さぶるセリフ（日本語で100文字程度）を、メンバーの掛け合いで作成してください。
    """
    user_prompt = f"妨害行動『{enemy_card['name']}』を発動した時のセリフを生成してください。"
    
    if not api_key:
        if enemy_card["effect"] == "heal_guard":
            response_text = f"「{enemy_card['name']}！」 FA山下「我々のバリュエーションは完璧です。防壁を再構築します！」"
        elif enemy_card["effect"] == "dmg_hp":
            response_text = f"「{enemy_card['name']}！」 親族専務「買収後に待遇が下がるなら、従業員全員で辞めてやる！」"
        else:
            response_text = f"「{enemy_card['name']}！」 FA鈴木「バリューの再査定を行いました。買収額を引き上げ（引き下げ）ます。」"
        return enemy_card, response_text

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction
            )
        )
        return enemy_card, response.text.strip()
    except Exception:
        return enemy_card, f"「{enemy_card['name']}」を発動！こちらの条件を飲んでもらおう。"

# ----------------- M&A診断士の最終戦術レビュー -----------------
def generate_final_review(role: str, scenario_id: str, final_price: int, final_hp: int, final_guard: int, history: list, api_key: str = None) -> str:
    sc = SCENARIOS[scenario_id]
    details = sc["buyer_path"] if role == "buyer" else sc["seller_path"]
    
    success = False
    if final_hp > 0 and final_guard <= 0:
        if role == "buyer":
            success = final_price <= details["target_price"]
        else:
            success = final_price >= details["target_price"]
            
    history_text = ""
    for h in history[-8:]:
        history_text += f"{'相手' if h['role']=='seller' else 'プレイヤー'}: {h['text']}\n"
        
    system_instruction = """
    あなたはM&Aを熟知した「伝説の中小企業診断士」です。
    今回の交渉カードバトルを行ったプレイヤーに対し、プロフェッショナルかつ親しみやすい診断士（関西弁のアドバイザー）の口調で、非常に熱い戦術講評レポートを作成してください。
    
    構成：
    1. 結果評価（S〜Cランク）と、授与するユニークな「M&A称号（例：PMIの魔術師、強欲ハゲタカ退治人、交渉破綻の風雲児など）」
    2. 交渉のカードさばきの分析
    3. 中小企業診断士としての熱い教訓とエール
    """
    
    user_prompt = f"""
    対象案件：{sc['company']}
    プレイヤーの立場：{"買収側アドバイザー" if role=="buyer" else "売却側アドバイザー"}
    初期提示価格：{details['asking_price']}万円
    クリア基準：{"買収価格が" + str(details['target_price']) + "万円以下で防壁0%" if role=="buyer" else "売却価格が" + str(details['target_price']) + "万円以上で買収渋り0%"}
    
    バトル結果：
    - 最終成約額：{final_price}万円
    - 最終プレイヤーHP：{final_hp}%
    - 最終敵防壁：{final_guard}%
    - 交渉の勝敗：{"成功 (ディール成約)" if success else "失敗 (交渉破綻)"}
    
    会話履歴（一部）：
    {history_text}
    """
    
    if not api_key:
        rank = "S" if success else "B"
        title = "伝説のM&A診断士" if success else "駆け出しアドバイザー"
        return f"""
        ### 👨‍🏫 伝説のM&A診断士による戦術レビュー
        
        **1. 評価ランク: {rank} (称号: {title})**
        
        お疲れさん！素晴らしいカードさばきやったで。{"買収側の嘘をDDで見抜いて『異議あり！』で一気に論破し、見事に目標を達成したな。プロ顔負けの手腕や！" if success else "結果は惜しくも目標未達やけど、M&Aは駆け引きの連続。今回の失敗を次に活かせばええんや。"}
        
        **2. 交渉の分析**
        - **DDカードと『異議あり！』のコンボ**: 調査で証拠を揃えてから一気に問い詰める逆転演出は、審査員にも強烈にアピールできていたで。
        - **会話のスムーズさ**: 1回ごとのアクションと反撃の往復により、生きた交渉らしいテンポ感を生み出せていた。
        
        **3. 診断士からの教訓**
        中小企業M&Aの最前線では、買い手も売り手も、お互い必死や。だからこそ、表面の数字に惑わされず、相手の『本音と裏計画』をデューデリジェンスで暴き出す冷静さが重要になる。笠置さんの診断士としてのスキルが光る最高のディールやった！
        """

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction
            )
        )
        return response.text.strip()
    except Exception:
        return "レビューの生成に失敗しました。しかし、君のM&Aへの熱きスピリットは伝わったで！"

# ----------------- AIによる会話連動型カード生成 -----------------
def generate_dynamic_cards(role: str, scenario_id: str, history: list, hints: list, api_key: str = None) -> list:
    if not api_key:
        # APIキーがない場合の代替処理：固定デッキからランダムに5枚（重複なし）
        deck = CARDS[role]
        selected = random.sample(deck, 5)
        # 固定カードを動的効果フォーマットに合わせる
        formatted = []
        for c in selected:
            effect = {
                "guard_damage": 20 if c["type"] == "talk" else (15 if c["type"] == "dd" else 50),
                "hp_restore": 20 if "passion" in c["id"] or "guarantee" in c["id"] else 0,
                "price_change": 0,
                "is_dd": c["type"] == "dd",
                "dd_type": "financial" if "financial" in c["id"] else ("hr_operational" if "hr" in c["id"] else ""),
                "is_confront": c["type"] == "confront"
            }
            # 価格微調整
            if c["id"] in ["b_synergy", "s_synergy"]:
                effect["price_change"] = -300 if role == "buyer" else 300
            elif c["id"] == "b_cash":
                effect["price_change"] = 500
            elif c["id"] == "s_discount":
                effect["price_change"] = -500
            elif c["id"] in ["b_objection", "s_objection"]:
                effect["price_change"] = -2000 if role == "buyer" else 2000
                
            formatted.append({
                "id": c["id"],
                "name": c["name"],
                "desc": c["desc"],
                "type": c["type"],
                "effect": effect
            })
        return formatted

    sc = SCENARIOS[scenario_id]
    details = sc["buyer_path"] if role == "buyer" else sc["seller_path"]
    
    has_financial = any(h["type"] == "financial" for h in hints)
    has_hr = any(h["type"] == "hr_operational" for h in hints)
    has_any = len(hints) > 0
    
    formatted_history = ""
    for h in history[-4:]:
        formatted_history += f"{'相手' if h['role']=='seller' else 'プレイヤー'}: {h['text']}\n"
        
    system_instruction = f"""
    あなたはM&A交渉ゲーム「熱血！買収ディール」のAIゲームマスター（カードプランナー）です。
    相手（{details['name']}）の直前の主張や現在の交渉状況を読み取り、プレイヤー（診断士アドバイザー）の手札にふさわしい**「会話連動型の選択肢カード」を【必ず正確に5枚】**作成してJSON形式で返してください。
    
    【カード生成のルール】
    1. 生成する枚数は必ず「5枚」です。
    2. それぞれのカードは、相手の発言や態度に対する診断士らしいリアルな「返答・交渉・調査」のアクションを表し、タイトルと説明文（desc）を持ちます。
    3. 各カードの効果（effect）をJSONパラメータとして定義してください：
       - `guard_damage`: 相手の交渉防壁（ Reluctance ）を崩す威力（10 〜 40 の整数）。会話が的確であるほど高威力にします。
       - `hp_restore`: 診断士としての信頼度HPを回復する量（0 〜 30 の整数）。相手の懸念（雇用やキーパーソンの心境など）に優しく寄り添うカードで有効にします。
       - `price_change`: この発言による提示額の変動幅（単位は万円）。安く買いたい（買収側）か、高く売りたい（売却側）かに基づいて設定します（例: -300 〜 500）。
       - `is_dd`: デューデリジェンス（調査）カードかどうか（true または false）。
       - `dd_type`: 調査対象の種類（"financial" または "hr_operational" または ""）。
       - `is_confront`: 暴露（異議あり！）カードかどうか（true または false）。
       
    【調査（dd）および異議あり（confront）カードの特別配分ルール】
    - 現在の証拠所持状況：
      * 財務証拠未所持 (has_financial={has_financial})：もしこれがFalseなら、5枚の中に1枚、財務調査を行うカード（例:「🔍 財務帳簿の徹底監査」）を入れ、`is_dd: true`, `dd_type: "financial"` としてください。
      * 労務・業務証拠未所持 (has_hr={has_hr})：もしこれがFalseなら、5枚の中に1枚、労務・技術調査を行うカード（例:「⚙️ 工房現場・関係者ヒアリング」）を入れ、`is_dd: true`, `dd_type: "hr_operational"` としてください。
      * 証拠所持数 (has_any={has_any})：もしこれがTrue（＝1つ以上の証拠がある）なら、5枚の中に必ず1枚、突きつけ（異議あり！）カード（タイトルは「💥 異議あり！」または「💥 くらえ！」）を入れ、`is_confront: true` としてください。そのカードは、防壁を50%削り、価格を{"2,000万円減額" if role=="buyer" else "2,000万円増額"}する効果を持ちます。
      
    必ず以下のJSON形式のみを出力してください。説明や余計なマークダウンは一切不要です。
    
    JSON形式：
    {{
      "cards": [
        {{
          "id": "dynamic_card_1",
          "name": "カードの短い名前（例: 🤝 雇用継続の条件明文化）",
          "desc": "カードの説明文（例: 社長の心配を解消するため、全員の雇用継続を確約。HPが25回復するが、価格が200万円上昇する。）",
          "type": "talk",
          "effect": {{
            "guard_damage": 15,
            "hp_restore": 25,
            "price_change": 200,
            "is_dd": false,
            "dd_type": "",
            "is_confront": false
          }}
        }},
        ... （合計5枚）
      ]
    }}
    """
    
    user_prompt = f"""
    --- 現在の取引状況 ---
    対象会社: {sc['company']}
    プレイヤーの立場: {"買収側アドバイザー（買い手）" if role == 'buyer' else "売却側アドバイザー（売り手）"}
    
    --- 最近の会話履歴 ---
    {formatted_history}
    
    相手の直前の発言や態度を踏まえ、プレイヤーの手札にふさわしい対話連動カード5枚を生成してください。
    """
    
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                response_mime_type="application/json"
            )
        )
        data = json.loads(response.text)
        cards = data.get("cards", [])
        if len(cards) == 5:
            # 汎用タイプ属性の追加
            for idx, c in enumerate(cards):
                if c["effect"].get("is_dd"):
                    c["type"] = "dd"
                elif c["effect"].get("is_confront"):
                    c["type"] = "confront"
                else:
                    c["type"] = "talk"
                c["id"] = f"dynamic_{role}_{idx}_{st.session_state.turn}"
            return cards
    except Exception as e:
        pass
        
    # エラー時のフォールバック
    return generate_dynamic_cards(role, scenario_id, history, hints, api_key=None)
