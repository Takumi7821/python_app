# Streamlit × Gemini で作る AIライティングツール 解説

---

## このアプリは何をするもの？

`app.py` 1ファイルだけで動く **AIライティングツール** です。ブラウザ上のUIからテキストを入力すると、Gemini AIが文章を生成してリアルタイムに表示します。

---

## 全体の構成（骨格）

```
app.py
 ├── ① ライブラリの読み込み・環境変数の設定
 ├── ② ページの見た目（CSS）の設定
 ├── ③ Gemini クライアントの初期化
 ├── ④ ストリーミング表示の関数
 ├── ⑤ サイドバー（ツール選択メニュー）
 └── ⑥ 各ツールの画面（8種類）
```

---

## ① ライブラリの読み込み

```python
import os
import google.generativeai as genai
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
```

| ライブラリ | 役割 |
|---|---|
| `google.generativeai` | Gemini API を呼び出す |
| `streamlit` | ブラウザのUIを作る |
| `dotenv` | `.env` ファイルから `GEMINI_API_KEY` を読み込む |

`load_dotenv()` が最初に実行されることで、`.env` のキーが環境変数として使えるようになります。

---

## ② ページの見た目（CSS）

```python
st.set_page_config(page_title="AIライティングツール", ...)
st.markdown("""<style> ... </style>""", unsafe_allow_html=True)
```

Streamlit はデフォルトのデザインがありますが、`st.markdown` でCSSを直接書き込むことでテキストエリアのフォントサイズや出力ボックスの見た目をカスタマイズしています。

---

## ③ Gemini クライアントの初期化

```python
@st.cache_resource
def configure_genai():
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    return True
```

`@st.cache_resource` がポイントです。Streamlit はユーザーが操作するたびにコードを上から再実行する仕組みですが、このデコレータをつけると **初回だけ実行してキャッシュ** します。APIキーの設定が何度も走らないよう効率化しています。

---

## ④ AIの回答をリアルタイム表示する関数（核心部分）

```python
def stream_response(prompt: str, system: str = "") -> str:
    configure_genai()
    response_container = st.empty()  # 空の表示エリアを確保
    full_text = ""

    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        system_instruction=system  # AIへの役割指示
    )

    response = model.generate_content(prompt, stream=True)  # ストリーミング
    for chunk in response:
        if chunk.text:
            full_text += chunk.text
            response_container.markdown(full_text)  # 随時更新

    return full_text
```

**ストリーミング** とは、AIの回答が完全に生成されるのを待たずに、生成されたテキストを少しずつ画面に表示する仕組みです。

流れはこうです：

```
Gemini が少し生成 → chunk として届く → full_text に追記 → 画面を更新
      ↑___________________________________________↓ （繰り返し）
```

`st.empty()` で事前に「表示スペース」を確保しておき、`response_container.markdown(full_text)` で同じ場所を上書きし続けることで、文字が流れるように出てくる演出を実現しています。

---

## ⑤ サイドバー（ツール選択）

```python
TOOLS = {
    "📝 ブログ記事執筆": "blog",
    "📧 メール返信文生成": "email",
    ...
}

selected_label = st.sidebar.radio("機能を選択", list(TOOLS.keys()))
tool = TOOLS[selected_label]
```

`TOOLS` は表示名とコード内キーの対応表です。`st.sidebar.radio` でラジオボタンを生成し、選択された項目のキー（`"blog"` など）を `tool` に格納します。

---

## ⑥ 各ツールの画面（if/elif の分岐）

```python
if tool == "blog":
    # ブログ記事UIと処理
elif tool == "email":
    # メール返信UIと処理
elif tool == "summarize":
    ...
```

8つのツールがすべて `if/elif` で切り替わります。どのツールも同じ3ステップで構成されています：

```
1. 入力フォームを表示（st.text_input / st.selectbox など）
        ↓
2. ボタンが押されたらプロンプト文字列を組み立てる
        ↓
3. stream_response(prompt, system) を呼び出してAIの回答を表示
```

たとえばブログ記事ツールのプロンプト組み立ては：

```python
prompt = f"""以下の条件でブログ記事を執筆してください。

テーマ: {topic}
SEOキーワード: {keywords}
文体: {tone}
...
"""
system = "あなたはSEOとコンテンツマーケティングの専門家です。"
stream_response(prompt, system)
```

ユーザーの入力値をf文字列で埋め込み、自然言語の指示としてGeminiに渡しています。`system` はAIに「どんな専門家として振る舞うか」を指定するものです。

---

## まとめ：データの流れ

```
ユーザーがフォームに入力
        ↓
「生成する」ボタンを押す
        ↓
入力値をf文字列でプロンプトに組み立てる
        ↓
stream_response() → Gemini 2.5 Flash に送信
        ↓
回答がchunkで届くたびに画面を更新（ストリーミング）
        ↓
ユーザーがリアルタイムで回答を読める
```

シンプルですが、`@st.cache_resource` でのキャッシュとストリーミング表示の2点がこのアプリの技術的な肝です。
