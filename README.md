# Shishigawa portable multi-ASV simulator

このディレクトリを丸ごとコピーし、Linux x86_64 / NVIDIA GPU / X11 環境で起動します。地形、shoreline Z=0 transition、rectangular blue water、structures、ASV1/2/3 は元のファイルをそのまま内包しています。ASV2/3 は元の処理で ASV1 の後方 3m / 6m に配置します。

初回 build はインターネット接続が必要です（公開 Docker base image、APT、GitHub、GeographicLib）。Docker image は archive に含めません。実行時の Fuel model ダウンロード、外部 gz_models、他の作業ディレクトリは不要です。

## 新PCでの準備と起動

1. Ubuntu 22.04/24.04 x86_64 に Docker Engine と Docker Compose plugin を導入します。`docker version` / `docker compose version` が成功し、一般ユーザーで Docker を実行できることを確認します。GPU の compose 指定には Compose 2.30 以降を使用します。
2. NVIDIA driver と NVIDIA Container Toolkit を導入し、`sudo nvidia-ctk runtime configure --runtime=docker`、`sudo systemctl restart docker` を実行します。`nvidia-smi` と `docker run --rm --gpus all ubuntu:22.04 nvidia-smi` が成功することを確認します。
3. デスクトップの X11 セッションで `xhost +local:docker` を実行します。Wayland の場合は XWayland と実際の DISPLAY/socket を確認します。
4. ディレクトリを `~/Docker_ws/gazebo_asv_multi_portable/` へコピー、または archive を `~/Docker_ws/` で展開します。
5. 下記の `.env` を作成し、DISPLAY、Mission Planner PC、各カメラ受信PCのアドレスを設定します。

```bash
cd ~/Docker_ws/gazebo_asv_multi_portable
cp .env.example .env
# .env を編集（DISPLAY は実際の echo $DISPLAY に合わせる）
python3 scripts/portable_qa.py
```

6. 単独で build する場合：

```bash
docker compose -f compose.shishigawa.multi.yaml build
```

7. 起動（build と起動を一度に実行可能）：

```bash
xhost +local:docker
docker compose -f compose.shishigawa.multi.yaml up --build
```

バックグラウンド起動は `up --build -d`。状態は `docker compose -f compose.shishigawa.multi.yaml ps`、ログは `logs -f`。

8. GCS_HOST の Mission Planner PC で UDP ポート 14551 / 14552 / 14553 をそれぞれ受信します。ファイアウォールで UDP を許可し、SYSID 1 / 2 / 3 の heartbeat と位置を確認します。SITL の TCP 5760 / 5770 / 5780 は Docker 内部で MAVROS に接続します。
9. カメラ受信PCで UDP 5600 を許可します。映像は H.264/RTP（payload 96）です。GStreamer 受信例：

```bash
gst-launch-1.0 udpsrc port=5600 caps='application/x-rtp,media=video,encoding-name=H264,payload=96,clock-rate=90000' ! rtph264depay ! h264parse ! avdec_h264 ! videoconvert ! autovideosink sync=false
```

3艇を同じPCで受信する場合は `.env` の UDP_HOST を共通にし、UDP_PORT を 5600 / 5601 / 5602 に分けます。ROS topic は `/asv1/camera/front/image`、`/asv2/camera/front/image`、`/asv3/camera/front/image`。各 streamer の `First image received` と `Streaming status` を確認します。

10. 停止：

```bash
docker compose -f compose.shishigawa.multi.yaml down
xhost -local:docker
```

## 構成とホスト依存

`compose.shishigawa.multi.yaml` に全4 image の build を定義。Gazebo/SITL の旧ローカル親 image の recipe も Dockerfile に展開しました。VRX、ardupilot_gazebo、ArduPilot は旧動作 image の commit に固定し、multi-instance patch を内包しています。APT / 公開 base image は固定されていないため、完全なオフライン構成や bit-for-bit image 再現ではありません。

ホスト bind mount はプロジェクト内の `./worlds`、`./models`、`./scripts` と X11 用の `/tmp/.X11-unix` のみです。X11 socket はホスト標準のインターフェースです。DISPLAY は環境変数、GPU は `gpus: all` 相当で全 NVIDIA GPU を利用します。GCS_HOST と各 ASV_CAMERA_UDP_HOST/PORT は `.env.example` に設定例があります。Docker network と compose project は portable 専用のため、旧構成の container を置き換えません。同じ GCS/camera 宛先に旧版と新版を同時送信しないでください。

`asset-manifest.json` と `scripts/portable_qa.py` でコピーした asset の SHA256、model URI、compose、艇別接続設定を検査できます。検証結果と移植判定は `REPORT.md` に記載します。

## Google Drive コピー

指定の `~/gdrive/shishigawa_world/gazebo_asv_multi_portable/` に --delete を使わずコピーします。ただし旧PCの `~/gdrive` は通常のローカルディレクトリで、Drive mount はありません。クラウド同期は未実行（mount 未提供）です。Drive mount の準備後、`REPORT.md` の rsync コマンドで同期してください。

## ハイブリッドGPUノートPC

Gazebo container に `__NV_PRIME_RENDER_OFFLOAD=1` と `__GLX_VENDOR_LIBRARY_NAME=nvidia` を明示的に渡します。ホストで同じ変数を指定した glxinfo が NVIDIA を示しても、container 内で同じ GPU が使われる証明にはなりません。compose の `gpus` は GPU を公開する設定で、描画GPUの選択も必要です。

変更後は image の再buildは不要です。

```bash
docker compose -f compose.shishigawa.multi.yaml up -d --force-recreate gazebo-shishigawa
docker compose -f compose.shishigawa.multi.yaml exec gazebo-shishigawa bash -lc 'apt-get update && apt-get install -y --no-install-recommends mesa-utils && glxinfo -B'
```

診断用 mesa-utils は上記の実行中 container にのみ導入します。renderer が NVIDIA GPU であることを確認してください。llvmpipe / softpipe はソフトウェア描画です。Gazebo の実際の描画も確認するには同 container の `/tmp/ogre2.log`（存在する場合）の renderer 記録とホストの `nvidia-smi` を確認します。対象ノートPCでの改善は未検証です。

PRIME の説明: https://download.nvidia.com/XFree86/Linux-x86_64/550.78/README/primerenderoffload.html
