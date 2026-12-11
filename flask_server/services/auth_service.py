# ===========================================
# Basic認証・TOTP認証
# ===========================================

import os
import pyotp
from dotenv import load_dotenv

# .envを読み込む
load_dotenv()


# Basic認証設定
BASIC_USERNAME = os.getenv("BASIC_USERNAME")
BASIC_PASSWORD = os.getenv("BASIC_PASSWORD")

# TOTP認証設定
SECRET_KEY = os.getenv("TOTP_SECRET")

# 設定不足の場合はエラー
if not BASIC_USERNAME or not BASIC_PASSWORD:
    raise RuntimeError("Basic認証の設定が不足しています")

if not SECRET_KEY:
    raise RuntimeError("TOTP秘密情報が設定されていません")

totp = pyotp.TOTP(SECRET_KEY)


def check_auth(username, password):
    """Basic認証を確認する"""

    return (
        username == BASIC_USERNAME
        and password == BASIC_PASSWORD
    )


def verify_totp(code):
    """TOTP認証を確認する"""

    if not code:
        return False

    return totp.verify(code, valid_window=1)
