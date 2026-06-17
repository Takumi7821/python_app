# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands（コマンド）

```bash
# 依存パッケージのインストール
pip3 install -r requirements.txt

# アプリの起動
streamlit run app.py

# ブラウザを自動で開かずに起動
streamlit run app.py --server.headless true
```

## Environment Setup（環境変数のセットアップ）

`.env.example` を `.env` にコピーして Anthropic の API キーを設定する：

```
ANTHROPIC_API_KEY=your_api_key_here
```

`python-dotenv` が起動時に自動で読み込む。

## Architecture（アーキテクチャ）

`app.py` 1ファイルで完結する Streamlit アプリ。別モジュールやバックエンドサーバーは存在しない。

**`app.py` の主要コンポーネント：**
- `get_client()` — `anthropic.Anthropic()` のキャッシュ済みインスタンス（セッションごとに1回だけ生成）
- `stream_response(prompt, system)` — `st.empty()` を使い Claude のレスポンスをストリーミング表示。モデルは `claude-opus-4-8`、`"thinking": {"type": "adaptive"}`、`max_tokens=8192` を使用
- サイドバーの `TOOLS` 辞書が表示ラベルとツールキーを対応付け、`st.sidebar.radio` で表示セクションを切り替える
- 各ツール（`blog` / `email` / `summarize` / `sns` / `product` / `rewrite` / `title` / `press`）は `if/elif` ブロックとして実装：入力収集 → プロンプト生成 → `stream_response` 呼び出しの流れ

**制約：** `thinking` パラメータは Extended Thinking 対応モデル（`claude-opus-4-8` 以降）が必要。モデル変更時はサポート状況を事前に確認すること。
