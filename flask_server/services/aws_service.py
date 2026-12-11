# ===========================================
# AWSへの接続処理は aws_service.py
# AWS接続・EC2情報取得・起動停止
# 接続先EC2の情報取得
# IM-Server01の情報取得
# SSH接続先の判定
# 踏み台経由の接続コマンド作成
# Macのターミナル起動
# ===========================================

import os
import boto3
from dotenv import load_dotenv
from botocore.exceptions import BotoCoreError, ClientError

# .envを読み込む
ENV_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    ".env"
)
load_dotenv(ENV_PATH)

# AWS接続設定
AWS_PROFILE = os.getenv("AWS_PROFILE", "default")
AWS_REGION = os.getenv("AWS_REGION", "ap-northeast-1")

aws_session = boto3.Session(
    profile_name=AWS_PROFILE
)


def get_ec2_client():
    """EC2クライアントを取得する"""
    return aws_session.client(
        "ec2",
        region_name=AWS_REGION
    )


def get_ec2_instances():
    """EC2インスタンス一覧を取得する"""
    ec2 = get_ec2_client()

    paginator = ec2.get_paginator("describe_instances")

    instances = []

    for page in paginator.paginate():
        for reservation in page["Reservations"]:
            for instance in reservation["Instances"]:

                name = next(
                    (
                        tag["Value"]
                        for tag in instance.get("Tags", [])
                        if tag["Key"] == "Name"
                    ),
                    "名称未設定"
                )

                instances.append({
                    "name": name,
                    "id": instance["InstanceId"],
                    "type": instance["InstanceType"],
                    "state": instance["State"]["Name"],
                    "private_ip": instance.get("PrivateIpAddress", "-"),
                    "public_ip": instance.get("PublicIpAddress", "-"),
                    "az": instance["Placement"]["AvailabilityZone"]
                })

    instances.sort(key=lambda x: x["name"])

    return instances

# EC2起動・停止・再起動処理
def manage_ec2_instance(instance_id, action):
    """EC2インスタンスの起動・停止・再起動"""

    if action not in ["start", "stop", "reboot"]:
        raise ValueError("不正な操作です")

    ec2 = get_ec2_client()

    # インスタンスの現在状態を確認
    response = ec2.describe_instances(
        InstanceIds=[instance_id]
    )

    instances = [
        instance
        for reservation in response.get("Reservations", [])
        for instance in reservation.get("Instances", [])
    ]

    if not instances:
        raise ValueError("EC2インスタンスが見つかりません")

    state = instances[0]["State"]["Name"]

    if action == "start":
        if state != "stopped":
            raise ValueError("停止中のインスタンスのみ起動できます")

        ec2.start_instances(InstanceIds=[instance_id])

    elif action == "stop":
        if state != "running":
            raise ValueError("起動中のインスタンスのみ停止できます")

        ec2.stop_instances(InstanceIds=[instance_id])

    elif action == "reboot":
        if state != "running":
            raise ValueError("起動中のインスタンスのみ再起動できます")

        ec2.reboot_instances(InstanceIds=[instance_id])

    return f"{instance_id} の {action} を受け付けました"


# 踏み台サーバーのインスタンスID
IM_SERVER_INSTANCE_ID = os.getenv("IM_SERVER_INSTANCE_ID")

if not IM_SERVER_INSTANCE_ID:
    raise RuntimeError("踏み台サーバーのインスタンスIDが設定されていません")


def get_im_server_info():
    """IM-Server01の最新情報をAWSから取得する"""

    ec2 = get_ec2_client()

    response = ec2.describe_instances(
        InstanceIds=[IM_SERVER_INSTANCE_ID]
    )

# 踏み台サーバー（IM-Server01）の情報取得処理
    instances = [
        instance
        for reservation in response.get("Reservations", [])
        for instance in reservation.get("Instances", [])
    ]

    if not instances:
        raise Exception("IM-Server01が見つかりません")

    instance = instances[0]

    return {
        "state": instance["State"]["Name"],
        "public_ip": instance.get("PublicIpAddress"),
        "private_ip": instance.get("PrivateIpAddress")
    }

# SSH接続先のEC2情報を取得する処理
def get_ec2_instance_info(instance_id):
    """指定したEC2インスタンスの情報を取得する"""

    ec2 = get_ec2_client()

    response = ec2.describe_instances(
        InstanceIds=[instance_id]
    )

    instances = [
        instance
        for reservation in response.get("Reservations", [])
        for instance in reservation.get("Instances", [])
    ]

    if not instances:
        raise ValueError("接続先EC2が見つかりません")

    instance = instances[0]

    return {
        "id": instance["InstanceId"],
        "state": instance["State"]["Name"],
        "public_ip": instance.get("PublicIpAddress"),
        "private_ip": instance.get("PrivateIpAddress")
    }
