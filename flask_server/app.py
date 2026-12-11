# ===========================================
# 画面表示と各処理の呼び出し
# Flask画面・認証・URL制御
# ===========================================

from flask import (
    Flask,
    request,
    render_template,
    render_template_string,
    Response,
    redirect,
    url_for
)

import re

#app.pyとaws_service.pyを接続
from services.aws_service import (
    get_ec2_instances,
    manage_ec2_instance,
    get_im_server_info,
    get_ec2_instance_info
)

from services.ssh_service import (
    open_ssh_terminal,
    IM_SERVER_INSTANCE_ID
)

from services.auth_service import (
    check_auth,
    verify_totp
)


from botocore.exceptions import BotoCoreError, ClientError

app = Flask(__name__)


def authenticate():
    return Response(
        '認証が必要です', 401,
        {'WWW-Authenticate': 'Basic realm="Login Required"'}
    )

@app.before_request
def require_basic_auth():
    auth = request.authorization
    if not auth or not check_auth(auth.username, auth.password):
        return authenticate()


@app.route("/")
def index():
    try:
        instances = get_ec2_instances()

        return render_template(
            "index.html",
            instances=instances,
            error=None,
            message=request.args.get("message")
        )

    except (BotoCoreError, ClientError) as e:
        return render_template(
            "index.html",
            instances=[],
            error=str(e),
            message=None
        )


@app.route("/ec2/<instance_id>/<action>", methods=["POST"])
def manage_ec2(instance_id, action):

    # インスタンスIDの形式を確認
    if not re.fullmatch(r"i-[0-9a-f]{8,17}", instance_id):
        return "不正なインスタンスIDです", 400

    # 操作内容を制限
    if action not in ["start", "stop", "reboot"]:
        return "不正な操作です", 400

    # TOTP認証
    user_otp = request.form.get("otp", "")

    if not verify_totp(user_otp):
        return redirect(
            url_for("index", message="認証コードが正しくありません")
        )

    try:
        message = manage_ec2_instance(instance_id, action)

        return redirect(url_for("index", message=message))

    except ValueError as e:
        return redirect(url_for("index", message=str(e)))

    except (BotoCoreError, ClientError) as e:
        return redirect(
            url_for("index", message=f"AWS操作エラー: {str(e)}")
        )


# SSH接続処理
@app.route("/ssh/<instance_id>", methods=["GET", "POST"])
def ssh_test(instance_id):
    result = ""

    # インスタンスIDの形式を確認
    if not re.fullmatch(r"i-[0-9a-f]{8,17}", instance_id):
        return "不正なインスタンスIDです", 400

    if request.method == "POST":
        otp = request.form.get("otp", "")

        # TOTP認証
        if not verify_totp(otp):
            result = "認証コードが正しくありません"

        else:
            try:
                # 接続先EC2の情報を取得
                target = get_ec2_instance_info(instance_id)

                if target["state"] != "running":
                    raise ValueError("接続先EC2が起動していません")

                # 踏み台サーバーの情報を取得
                im = get_im_server_info()

                if im["state"] != "running":
                    raise ValueError("IM-Server01が起動していません")

                if not im["public_ip"]:
                    raise ValueError(
                        "IM-Server01のパブリックIPを取得できません"
                    )

                # SSH接続先のIPを決定
                if instance_id == IM_SERVER_INSTANCE_ID:
                    target_ip = target["public_ip"]
                else:
                    target_ip = target["private_ip"]

                # SSH接続を開始
                result = open_ssh_terminal(
                    instance_id=instance_id,
                    target_ip=target_ip,
                    im_public_ip=im["public_ip"]
                )

            except Exception as e:
                result = f"SSH起動エラー: {e}"

    return render_template_string("""
        <h2>EC2 SSH接続</h2>

        <p>接続先：{{ instance_id }}</p>

        <form method="POST">
            <input type="password"
                   name="otp"
                   placeholder="6桁コード"
                   maxlength="6"
                   required>

            <button type="submit">
                Macのターミナルで接続
            </button>
        </form>

        <p>{{ result }}</p>

        <a href="/">EC2一覧へ戻る</a>
    """, result=result, instance_id=instance_id)



if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5001,
        debug=False
    )
