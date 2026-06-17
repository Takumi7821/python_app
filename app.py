import os
import google.generativeai as genai
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="AIライティングツール",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .stTextArea textarea { font-size: 14px; }
    .output-box {
        background: #f8f9fa;
        border-radius: 8px;
        padding: 16px;
        border: 1px solid #e0e0e0;
        min-height: 200px;
    }
    .tool-description {
        color: #666;
        font-size: 14px;
        margin-bottom: 16px;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def configure_genai():
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    return True


def stream_response(prompt: str, system: str = "") -> str:
    configure_genai()
    response_container = st.empty()
    full_text = ""

    kwargs = {}
    if system:
        kwargs["system_instruction"] = system

    model = genai.GenerativeModel(model_name="gemini-2.5-flash", **kwargs)
    response = model.generate_content(prompt, stream=True)
    for chunk in response:
        if chunk.text:
            full_text += chunk.text
            response_container.markdown(full_text)

    return full_text


# --- Sidebar ---
st.sidebar.title("✍️ AIライティングツール")
st.sidebar.markdown("---")

TOOLS = {
    "📝 ブログ記事執筆": "blog",
    "📧 メール返信文生成": "email",
    "📋 文章要約": "summarize",
    "📱 SNS投稿文生成": "sns",
    "🏷️ 商品説明・キャッチコピー": "product",
    "✨ 文章リライト・改善": "rewrite",
    "💡 タイトル・見出し生成": "title",
    "📰 プレスリリース作成": "press",
}

selected_label = st.sidebar.radio("機能を選択", list(TOOLS.keys()))
tool = TOOLS[selected_label]

st.sidebar.markdown("---")
st.sidebar.info("Powered by Gemini 2.5 Flash")


# --- Main Content ---
st.title(selected_label)

# ===================== ブログ記事執筆 =====================
if tool == "blog":
    st.markdown('<p class="tool-description">テーマ・キーワードを入力するとSEOを意識したブログ記事を生成します。</p>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        topic = st.text_input("記事のテーマ・タイトル", placeholder="例: 初心者向けPython入門ガイド")
        keywords = st.text_input("SEOキーワード（カンマ区切り）", placeholder="例: Python, プログラミング, 初心者")
    with col2:
        tone = st.selectbox("文体・トーン", ["フォーマル（丁寧・ビジネス）", "カジュアル（親しみやすい）", "教育的（わかりやすい解説）", "エンタメ（楽しい・テンポよい）"])
        length = st.selectbox("記事の長さ", ["短め（500〜800文字）", "標準（1000〜1500文字）", "長め（2000〜3000文字）"])

    target = st.text_input("ターゲット読者", placeholder="例: プログラミング未経験の社会人")
    additional = st.text_area("補足情報・含めたい内容", placeholder="例: 実際のコード例を含めてほしい、図解の説明を入れてほしい", height=80)

    if st.button("記事を生成する", type="primary", use_container_width=True):
        if not topic:
            st.warning("記事のテーマを入力してください。")
        else:
            with st.spinner("記事を執筆中..."):
                prompt = f"""以下の条件でブログ記事を執筆してください。

テーマ: {topic}
SEOキーワード: {keywords or "指定なし"}
文体: {tone}
記事の長さ: {length}
ターゲット読者: {target or "一般読者"}
補足情報: {additional or "なし"}

記事はマークダウン形式で書いてください。見出し（H2、H3）を使い、読みやすく構成してください。
SEOキーワードを自然な形で文中に含めてください。"""

                system = "あなたはSEOとコンテンツマーケティングの専門家です。読者を引きつける高品質な日本語ブログ記事を執筆してください。"
                st.markdown("### 生成された記事")
                stream_response(prompt, system)


# ===================== メール返信文生成 =====================
elif tool == "email":
    st.markdown('<p class="tool-description">受信メールを貼り付けると適切な返信文を生成します。</p>', unsafe_allow_html=True)

    received_email = st.text_area("受信したメール本文", placeholder="ここに受信したメールを貼り付けてください...", height=200)

    col1, col2 = st.columns(2)
    with col1:
        reply_tone = st.selectbox("返信の文体", ["丁寧・ビジネス敬語", "カジュアル・フレンドリー", "簡潔・要点のみ"])
        reply_intent = st.selectbox("返信の意図", ["承諾・了承", "断り・辞退", "質問・確認", "情報提供・報告", "感謝", "その他"])
    with col2:
        sender_name = st.text_input("送信者名（任意）", placeholder="例: 山田太郎")
        your_name = st.text_input("自分の名前（任意）", placeholder="例: 田中花子")

    key_points = st.text_area("返信で必ず含めたいポイント", placeholder="例: 来週月曜日は都合がつかないことを伝える", height=80)

    if st.button("返信文を生成する", type="primary", use_container_width=True):
        if not received_email:
            st.warning("受信したメールを入力してください。")
        else:
            with st.spinner("返信文を作成中..."):
                prompt = f"""以下のメールへの返信文を作成してください。

【受信メール】
{received_email}

【条件】
- 文体: {reply_tone}
- 返信の意図: {reply_intent}
- 送信者名: {sender_name or "相手方"}
- 差出人名: {your_name or "私"}
- 必ず含めるポイント: {key_points or "なし"}

件名から本文まで完全な返信メールを作成してください。"""

                system = "あなたはビジネスコミュニケーションの専門家です。状況に応じた適切な日本語メールを作成してください。"
                st.markdown("### 生成された返信文")
                stream_response(prompt, system)


# ===================== 文章要約 =====================
elif tool == "summarize":
    st.markdown('<p class="tool-description">長い文章を指定した形式・長さで要約します。</p>', unsafe_allow_html=True)

    text_to_summarize = st.text_area("要約したい文章", placeholder="ここに要約したい文章を貼り付けてください...", height=250)

    col1, col2 = st.columns(2)
    with col1:
        summary_style = st.selectbox("要約スタイル", ["箇条書き（ポイント別）", "段落形式（流れを保つ）", "一文要約（超短縮）", "Q&A形式（よくある質問風）"])
        summary_length = st.selectbox("要約の長さ", ["超短め（100文字以内）", "短め（200〜300文字）", "標準（400〜600文字）", "詳細（800〜1000文字）"])
    with col2:
        summary_focus = st.text_input("特に注目したいポイント（任意）", placeholder="例: コスト・リスク・スケジュールに関する部分")
        summary_audience = st.selectbox("要約の対象者", ["一般向け", "専門家向け", "経営陣・意思決定者向け", "子供・学生向け"])

    if st.button("要約する", type="primary", use_container_width=True):
        if not text_to_summarize:
            st.warning("要約したい文章を入力してください。")
        else:
            with st.spinner("要約中..."):
                prompt = f"""以下の文章を要約してください。

【文章】
{text_to_summarize}

【条件】
- 要約スタイル: {summary_style}
- 要約の長さ: {summary_length}
- 注目ポイント: {summary_focus or "全体的な要点"}
- 対象者: {summary_audience}

指定された条件に従って要約してください。"""

                system = "あなたは情報整理と要約の専門家です。重要な情報を漏らさず、指定された形式と長さで的確に要約してください。"
                st.markdown("### 要約結果")
                stream_response(prompt, system)


# ===================== SNS投稿文生成 =====================
elif tool == "sns":
    st.markdown('<p class="tool-description">プラットフォームに合わせた最適なSNS投稿文を生成します。</p>', unsafe_allow_html=True)

    sns_topic = st.text_area("投稿したい内容・伝えたいこと", placeholder="例: 新商品のカフェラテを発売しました。コクが深く、朝のひとときにぴったりです。", height=120)

    col1, col2 = st.columns(2)
    with col1:
        platform = st.selectbox("プラットフォーム", ["X（旧Twitter）", "Instagram", "LinkedIn", "Facebook", "Threads"])
        sns_tone = st.selectbox("投稿のトーン", ["フレンドリー・親しみやすい", "プロフェッショナル・ビジネス", "ユーモラス・楽しい", "感動・共感を呼ぶ", "情報提供・教育的"])
    with col2:
        hashtag_count = st.slider("ハッシュタグの数", 0, 10, 5)
        variation_count = st.selectbox("バリエーション数", ["1パターン", "3パターン", "5パターン"])

    include_emoji = st.checkbox("絵文字を使用する", value=True)
    cta = st.text_input("Call to Action（任意）", placeholder="例: プロフィールのリンクから詳細をチェック！")

    if st.button("投稿文を生成する", type="primary", use_container_width=True):
        if not sns_topic:
            st.warning("投稿したい内容を入力してください。")
        else:
            with st.spinner("投稿文を作成中..."):
                platform_rules = {
                    "X（旧Twitter）": "140文字以内（日本語の場合）",
                    "Instagram": "2200文字以内、改行を活用",
                    "LinkedIn": "プロフェッショナルな口調、300〜1000文字推奨",
                    "Facebook": "自然な文体、500文字程度",
                    "Threads": "500文字以内、カジュアルな文体",
                }

                prompt = f"""以下の条件でSNS投稿文を作成してください。

【投稿内容】
{sns_topic}

【条件】
- プラットフォーム: {platform}（{platform_rules.get(platform, "")}）
- トーン: {sns_tone}
- ハッシュタグ数: {hashtag_count}個
- バリエーション数: {variation_count}
- 絵文字使用: {"はい" if include_emoji else "いいえ"}
- CTA: {cta or "なし"}

各バリエーションは明確に区切って表示してください。"""

                system = f"あなたはSNSマーケティングの専門家です。{platform}のアルゴリズムとユーザー行動を熟知した、エンゲージメントの高い投稿文を作成してください。"
                st.markdown("### 生成された投稿文")
                stream_response(prompt, system)


# ===================== 商品説明・キャッチコピー =====================
elif tool == "product":
    st.markdown('<p class="tool-description">商品・サービスの魅力を伝える説明文とキャッチコピーを生成します。</p>', unsafe_allow_html=True)

    product_name = st.text_input("商品・サービス名", placeholder="例: スマート水筒 AquaPro")
    product_features = st.text_area("特徴・強み（箇条書きで入力可）", placeholder="例:\n- 保温・保冷24時間\n- 抗菌素材使用\n- スリムで持ち運びやすい", height=120)

    col1, col2 = st.columns(2)
    with col1:
        product_target = st.text_input("ターゲット顧客", placeholder="例: アウトドア好きの20〜40代")
        product_price = st.text_input("価格帯（任意）", placeholder="例: 3,980円")
    with col2:
        use_case = st.text_input("使用シーン・用途", placeholder="例: キャンプ、通勤、スポーツ")
        content_type = st.multiselect("生成するコンテンツ", ["キャッチコピー（複数案）", "商品説明文（ECサイト用）", "商品説明文（短縮版）", "広告文（Google/Meta）"], default=["キャッチコピー（複数案）", "商品説明文（ECサイト用）"])

    if st.button("コピー・説明文を生成する", type="primary", use_container_width=True):
        if not product_name or not product_features:
            st.warning("商品名と特徴を入力してください。")
        else:
            with st.spinner("コンテンツを生成中..."):
                prompt = f"""以下の商品・サービスのコピーと説明文を作成してください。

【商品情報】
名前: {product_name}
特徴・強み: {product_features}
ターゲット顧客: {product_target or "一般消費者"}
価格帯: {product_price or "未定"}
使用シーン: {use_case or "日常使い"}

【生成するコンテンツ】
{chr(10).join(content_type) if content_type else "キャッチコピー、商品説明文"}

各コンテンツを明確に区切り、見出しをつけて出力してください。"""

                system = "あなたはコピーライティングとマーケティングの専門家です。顧客の感情に訴えかけ、購買意欲を高める魅力的な日本語コピーを作成してください。"
                st.markdown("### 生成されたコンテンツ")
                stream_response(prompt, system)


# ===================== 文章リライト・改善 =====================
elif tool == "rewrite":
    st.markdown('<p class="tool-description">既存の文章をより良く・わかりやすく書き直します。</p>', unsafe_allow_html=True)

    original_text = st.text_area("リライトしたい文章", placeholder="ここに改善したい文章を貼り付けてください...", height=200)

    col1, col2 = st.columns(2)
    with col1:
        rewrite_goal = st.multiselect("改善の目的", ["読みやすさ向上", "プロフェッショナルな印象に", "SEO最適化", "説得力を高める", "簡潔にする", "感情に訴える表現に", "わかりやすく（専門用語を減らす）"], default=["読みやすさ向上"])
        rewrite_tone = st.selectbox("希望する文体", ["元の文体を維持", "フォーマル・ビジネス", "カジュアル・親しみやすい", "簡潔・シンプル"])
    with col2:
        keep_length = st.checkbox("文章の長さを維持する", value=False)
        show_diff = st.checkbox("変更点の説明を含める", value=True)

    specific_request = st.text_area("具体的な改善指示（任意）", placeholder="例: 冒頭をもっとインパクトのある文章に、箇条書きを多用して欲しい", height=80)

    if st.button("リライトする", type="primary", use_container_width=True):
        if not original_text:
            st.warning("リライトしたい文章を入力してください。")
        else:
            with st.spinner("文章を改善中..."):
                prompt = f"""以下の文章をリライト・改善してください。

【元の文章】
{original_text}

【改善条件】
- 改善の目的: {", ".join(rewrite_goal) if rewrite_goal else "全般的な改善"}
- 文体: {rewrite_tone}
- 文章の長さ: {"元の長さを維持" if keep_length else "必要に応じて調整"}
- 具体的な指示: {specific_request or "なし"}

{"改善後の文章に続けて、主な変更点と理由を箇条書きで説明してください。" if show_diff else "改善後の文章のみ出力してください。"}"""

                system = "あなたはプロのエディター・ライターです。文章の質を高め、読者に伝わりやすい日本語に改善してください。"
                st.markdown("### リライト結果")
                stream_response(prompt, system)


# ===================== タイトル・見出し生成 =====================
elif tool == "title":
    st.markdown('<p class="tool-description">記事・コンテンツの魅力的なタイトルや見出しを複数案生成します。</p>', unsafe_allow_html=True)

    title_topic = st.text_area("記事・コンテンツの内容・テーマ", placeholder="例: 在宅ワークで生産性を上げるための時間管理術について書いた記事", height=100)

    col1, col2 = st.columns(2)
    with col1:
        title_type = st.selectbox("タイトルの種類", ["ブログ記事タイトル", "YouTube動画タイトル", "ニュース見出し", "メルマガ件名", "LP・ランディングページH1", "本・電子書籍タイトル"])
        title_count = st.slider("生成する案の数", 5, 20, 10)
    with col2:
        title_style = st.multiselect("スタイルの好み", ["数字を入れる（例：5つの方法）", "疑問形（例：〜できていますか？）", "インパクト重視", "SEO重視", "感情に訴える", "具体的・実践的"], default=["数字を入れる（例：5つの方法）", "インパクト重視"])
        keywords_for_title = st.text_input("含めたいキーワード（任意）", placeholder="例: 生産性, 在宅ワーク")

    if st.button("タイトルを生成する", type="primary", use_container_width=True):
        if not title_topic:
            st.warning("記事・コンテンツの内容を入力してください。")
        else:
            with st.spinner("タイトルを生成中..."):
                prompt = f"""以下の条件でタイトル・見出しの候補を生成してください。

【コンテンツ内容】
{title_topic}

【条件】
- タイトルの種類: {title_type}
- 生成数: {title_count}案
- スタイル: {", ".join(title_style) if title_style else "バランスよく"}
- 含めるキーワード: {keywords_for_title or "特になし"}

各タイトル案を番号付きリストで出力し、それぞれ一言コメント（なぜ効果的か）を付けてください。
最後に特におすすめの3案を「★おすすめ」として別途まとめてください。"""

                system = "あなたはSEOとコンテンツマーケティングの専門家です。クリック率（CTR）が高く、読者の興味を引く魅力的な日本語タイトルを生成してください。"
                st.markdown("### 生成されたタイトル案")
                stream_response(prompt, system)


# ===================== プレスリリース作成 =====================
elif tool == "press":
    st.markdown('<p class="tool-description">ニュース価値のあるプレスリリースを正式フォーマットで作成します。</p>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        company_name = st.text_input("会社・組織名", placeholder="例: 株式会社サンプル")
        press_date = st.date_input("発表日")
        press_category = st.selectbox("リリースの種類", ["新商品・サービス発表", "事業提携・協業", "人事・組織変更", "受賞・認定", "キャンペーン・イベント", "調査結果・レポート", "その他"])
    with col2:
        contact_name = st.text_input("広報担当者名（任意）", placeholder="例: 広報部 田中")
        contact_email = st.text_input("問い合わせ先メール（任意）", placeholder="例: pr@example.com")
        contact_phone = st.text_input("問い合わせ先電話（任意）", placeholder="例: 03-1234-5678")

    press_headline = st.text_input("ヘッドライン（主な発表内容を一文で）", placeholder="例: 株式会社サンプル、AIを活用した新サービス「〇〇」を2026年7月より提供開始")
    press_details = st.text_area("詳細情報・背景・特徴", placeholder="発表内容の詳細、背景、特徴、数値データなどを入力してください...", height=150)
    press_quote = st.text_area("代表者・担当者コメント（任意）", placeholder="例: 代表取締役社長 山田太郎のコメントを入れてください", height=80)

    if st.button("プレスリリースを作成する", type="primary", use_container_width=True):
        if not company_name or not press_headline or not press_details:
            st.warning("会社名、ヘッドライン、詳細情報を入力してください。")
        else:
            with st.spinner("プレスリリースを作成中..."):
                prompt = f"""以下の情報をもとにプレスリリースを正式フォーマットで作成してください。

【基本情報】
会社名: {company_name}
発表日: {press_date}
リリース種別: {press_category}
ヘッドライン: {press_headline}

【詳細情報】
{press_details}

【コメント】
{press_quote or "なし"}

【問い合わせ先】
担当者: {contact_name or "広報担当"}
メール: {contact_email or "（省略）"}
電話: {contact_phone or "（省略）"}

日本のプレスリリース標準フォーマット（報道関係者各位、リード文、本文、会社概要、問い合わせ先）に従って作成してください。"""

                system = "あなたは広報・PR専門家です。メディアに取り上げられやすい、ニュース価値の高い日本語プレスリリースを作成してください。"
                st.markdown("### 生成されたプレスリリース")
                stream_response(prompt, system)
