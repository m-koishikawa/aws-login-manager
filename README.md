# AWS LOGIN MANAGER

AWSのEC2インスタンスをブラウザから管理し、MacのターミナルからSSH接続できる管理ツールです。

FlaskとBoto3を利用し、EC2インスタンスの一覧表示・起動・停止・再起動を行えます。

SSH接続では、踏み台サーバーを経由してプライベートIPのEC2インスタンスへ接続できます。

## 1. 主な機能

| 機能 | 内容 |
|---|---|
| EC2一覧表示 | AWS上のEC2インスタンス情報を取得 |
| EC2起動 | 停止中のインスタンスを起動 |
| EC2停止 | 起動中のインスタンスを停止 |
| EC2再起動 | 起動中のインスタンスを再起動 |
| Basic認証 | 管理画面へのアクセス制限 |
| TOTP認証 | EC2操作・SSH接続時の追加認証 |
| SSH接続 | Macのターミナルを自動起動 |
| 踏み台接続 | 踏み台サーバー経由でEC2へ接続 |

## 2. システム構成

### 使用技術

| 項目 | 技術 |
|---|---|
| 言語 | Python |
| Webフレームワーク | Flask |
| AWS操作 | Boto3 |
| SSH接続 | OpenSSH |
| 認証 | Basic認証 / TOTP |
| 設定管理 | python-dotenv |
| 対応OS | macOS（初期公開版） |

### SSH接続構成

```text
Mac
 |
 | SSH
 v
踏み台サーバー
 |
 | SSH
 v
接続先EC2
```

踏み台サーバー自身へ接続する場合は、Macから直接SSH接続します。

## 3. ファイル構成

```text
login_macro/
├── .gitignore
├── README.md
│
└── flask_server/
    ├── .env.example
    ├── requirements.txt
    ├── app.py
    │
    ├── services/
    │   ├── __init__.py
    │   ├── aws_service.py
    │   ├── ssh_service.py
    │   └── auth_service.py
    │
    └── templates/
        └── index.html
```

| ファイル | 役割 |
|---|---|
| app.py | Flaskの画面表示・URL制御 |
| aws_service.py | AWS接続・EC2情報取得・起動停止 |
| ssh_service.py | SSH接続・Macターミナル起動 |
| auth_service.py | Basic認証・TOTP認証 |
| index.html | EC2一覧・操作画面 |
| .env | 利用者自身の設定 |
| .env.example | 設定ファイルの見本 |
| requirements.txt | Python依存ライブラリ |

※ `.env` と仮想環境はGitHubに登録しません。

## 4. 導入方法

### ① リポジトリを取得

```bash
git clone <GitHubリポジトリのURL>
cd login_macro/flask_server
```

### ② Python仮想環境を作成

```bash
python3 -m venv venv
```

### ③ 仮想環境を有効化

```bash
source venv/bin/activate
```

### ④ 必要なライブラリをインストール

```bash
pip install -r requirements.txt
```

### ⑤ 設定ファイルを作成

```bash
cp .env.example .env
```

`.env` を開き、利用者自身の環境に合わせて設定します。

### ⑥ AWS CLIの設定

AWS CLIをインストールし、利用するAWSプロファイルを設定してください。

```bash
aws configure --profile default
```

AWSの認証情報は利用者自身のPCで管理します。

AWSアカウントへの接続確認：

```bash
aws sts get-caller-identity --profile default
```

## 5. 環境変数の設定

`.env` に以下の設定を行います。

```dotenv
# Basic認証
BASIC_USERNAME=admin
BASIC_PASSWORD=your-password

# TOTP認証
TOTP_SECRET=your-totp-secret

# AWS接続
AWS_PROFILE=default
AWS_REGION=ap-northeast-1

# 踏み台サーバー
IM_SERVER_INSTANCE_ID=i-xxxxxxxxxxxxxxxxx

# SSH接続
SSH_USER=ec2-user
SSH_KEY_PATH=~/.ssh/your-key.pem
```

各項目は利用者自身の環境に合わせて変更してください。

## 6. 起動方法

仮想環境を有効化した状態で実行します。

```bash
python app.py
```

ブラウザから以下にアクセスします。

```text
http://127.0.0.1:5001/
```

終了する場合は `Ctrl + C` を押してください。

## 7. AWS IAM権限

本アプリケーションでは、EC2の情報取得と操作にAWS APIを使用します。

主に以下の権限が必要です。

| IAMアクション | 用途 |
|---|---|
| ec2:DescribeInstances | EC2情報の取得 |
| ec2:StartInstances | EC2起動 |
| ec2:StopInstances | EC2停止 |
| ec2:RebootInstances | EC2再起動 |

実際の利用環境に合わせて、対象リソースを限定したIAMポリシーを設定してください。

## 8. セキュリティ上の注意

- AWS認証情報をソースコードに直接記載しないでください。
- `.env` をGitHubへ登録しないでください。
- SSH秘密鍵をGitHubへ登録しないでください。
- IAM権限は必要最小限にしてください。
- Basic認証とTOTPの認証情報を適切に管理してください。
- SSHホスト鍵の確認を省略しないでください。
- 本アプリケーションはローカル実行を前提としています。外部公開する場合は追加の安全対策が必要です。

## 9. 現在の対応状況

| 機能 | 状態 |
|---|---|
| AWS接続 | 実装済み |
| EC2一覧表示 | 実装済み |
| EC2起動・停止・再起動 | 実装済み |
| Basic認証 | 実装済み |
| TOTP認証 | 実装済み |
| 踏み台サーバー情報取得 | 実装済み |
| SSH接続 | 実装済み |
| Macターミナル自動起動 | 実装済み |
| AWS設定の外部化 | 実装済み |
| SSH設定の外部化 | 実装済み |

## 10. 今後の改善予定

- AWS IAM Identity Centerへの対応
- 一時認証情報への対応
- AWSプロファイル・リージョンの画面選択
- 操作履歴の記録
- SSH接続設定画面の追加
- Linux・Windowsへの対応
- 画面デザインの改善

## License

MIT License
