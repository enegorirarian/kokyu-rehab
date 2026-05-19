# kokyu-rehab スケジュール管理

Googleカレンダーと連携したターミナルスケジュール管理ツール。

## セットアップ

### 1. 依存パッケージをインストール
```bash
pip install -r requirements.txt
```

### 2. Google Calendar API の認証情報を取得

1. [Google Cloud Console](https://console.cloud.google.com/) でプロジェクトを作成
2. **APIとサービス → ライブラリ** から「Google Calendar API」を有効化
3. **APIとサービス → 認証情報** で「OAuth 2.0 クライアント ID」を作成
   - アプリケーションの種類: **デスクトップアプリ**
4. ダウンロードした JSON を `credentials/credentials.json` として保存

### 3. 初回認証

```bash
python main.py おはよう
```

ブラウザが開いてGoogleアカウントの認証を求めます。
許可すると `credentials/token.json` が自動生成され、以降は不要です。

---

## 使い方

### インタラクティブモード

```bash
python main.py
```

```
>> おはよう        # 今日の予定を一覧表示
>> 明日            # 明日の予定を表示
>> 通知            # 通知デーモンを起動（15分前にアラート）
>> ヘルプ          # コマンド一覧
>> 終了            # 終了
```

### 直接コマンド

```bash
python main.py おはよう    # 今日の予定を表示して終了
python main.py 明日        # 明日の予定
python main.py 通知        # 通知デーモン（別タブ/tmuxで起動推奨）
```

---

## 通知デーモン

別のターミナルウィンドウ（またはtmuxペイン）で起動します。  
イベント開始の **15分前** にターミナルへ通知を表示します。

```bash
python main.py 通知
```

停止するには `Ctrl+C` を押します。

---

## ファイル構成

```
kokyu-rehab/
├── main.py              # エントリーポイント
├── kokyu/
│   ├── gcal.py          # Google Calendar API クライアント
│   ├── display.py       # Richによるターミナル表示
│   └── notifier.py      # 通知デーモン
├── credentials/
│   ├── credentials.json # ← ここに置く（gitignore済み）
│   └── token.json       # 初回認証後に自動生成（gitignore済み）
└── requirements.txt
```
