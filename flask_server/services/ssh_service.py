# ===========================================
# SSH接続処理は ssh_service.py
# SSHコマンド作成・Macターミナル起動
# ===========================================

import os
import shlex
import subprocess
from dotenv import load_dotenv
from services.aws_service import IM_SERVER_INSTANCE_ID

# .envを読み込む
ENV_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    ".env"
)
load_dotenv(ENV_PATH)

# SSH設定
SSH_USER = os.getenv("SSH_USER")
SSH_KEY_PATH = os.path.expanduser(
    os.getenv("SSH_KEY_PATH", "")
)

if not SSH_USER or not SSH_KEY_PATH:
    raise RuntimeError("SSH接続設定が不足しています")


def open_ssh_terminal(instance_id, target_ip, im_public_ip):
    """MacのターミナルからSSH接続を開始する"""

    if not target_ip:
        raise ValueError("接続先のIPアドレスがありません")

    if not im_public_ip:
        raise ValueError("IM-Server01のパブリックIPがありません")

    if not os.path.isfile(SSH_KEY_PATH):
        raise FileNotFoundError("SSH秘密鍵が見つかりません")

    key = shlex.quote(SSH_KEY_PATH)

    # IM-Server01へ直接接続
    if instance_id == IM_SERVER_INSTANCE_ID:

        ssh_command = (
            f"ssh -i {key} "
            "-o IdentitiesOnly=yes "
            f"{SSH_USER}@{im_public_ip}"
        )

    # IM-Server01経由で接続
    else:

        proxy_command = (
            f"ssh -i {key} "
            "-o IdentitiesOnly=yes "
            f"-W %h:%p {SSH_USER}@{im_public_ip}"
        )

        ssh_command = (
            f"ssh -i {key} "
            "-o IdentitiesOnly=yes "
            f"-o ProxyCommand={shlex.quote(proxy_command)} "
            f"{SSH_USER}@{target_ip}"
        )

    # AppleScript用にエスケープ
    escaped_command = (
        ssh_command
        .replace("\\", "\\\\")
        .replace('"', '\\"')
    )

    script = (
        'tell application "Terminal" to '
        f'do script "{escaped_command}"'
    )

    subprocess.Popen([
        "osascript",
        "-e",
        script
    ])

    return "MacのターミナルでSSH接続を開始しました"
