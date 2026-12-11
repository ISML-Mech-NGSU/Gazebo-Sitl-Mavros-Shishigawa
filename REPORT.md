# Portable multi-ASV verification report

検証日: 2026-10-14（旧PC、Linux x86_64、NVIDIA GeForce RTX 5060 Ti、X11 DISPLAY=:0）。

## 構成

- portable ディレクトリを新規作成し、旧作業ディレクトリのファイルは変更していません。
- compose の全 build context は `.`。Gazebo / ArduPilot / MAVROS / camera の4 image を自動 build する recipe を内包。
- home 固有絶対パス依存なし。X11 の標準 socket bind のみホストインターフェースとして維持。
- Fuel model 依存なし。必要な8モデルと recursive URI closure を内包。
- ASV1 の評価済み override をコピー。ASV2/3 model と後方3m/6mの world 生成処理を維持。
- world geometry、terrain、shoreline、水面、structures は無変更。
- model 関連53ファイルを旧ソースと照合し SHA256 一致。world の SHA256 も manifest で固定。
- Docker image は archive 対象外。build の公開 base image / APT / GitHub 取得にはインターネットが必要。
- 旧4 image は `pre-portable-20261014` タグで退避しました。build 完了後も旧 image の ID はこのタグで参照可能です。

## QA

`docker compose -f compose.shishigawa.multi.yaml config` 成功。
`python3 scripts/portable_qa.py` 成功（context、Dockerfile、bind source、全 URI/asset hash、scripts、SYSID 1/2/3、SITL TCP 5760/5770/5780、GCS UDP 14551/14552/14553、namespace、camera topic、ASV2/3追加前のworld一致を検証）。

一次起動確認（旧動作 image と portable assets）: 全10 services running、3艇とも MAVROS connected=true、3カメラの First image received / Streaming status を確認。`scripts/runtime_qa.py` 成功。その後 portable project のみ down。

新規 build: 全4 image 成功。ローカル親 asv-* image を FROM に使用せず、公開 base image から構築しました。
最終起動: portable project を down した後、`docker compose -f compose.shishigawa.multi.yaml up --build -d` 成功。
`python3 scripts/runtime_qa.py` 成功: 全10 services running、3艇の `/asvN/mavros/state` は connected=true、3カメラとも実フレームを受信・配信。
MAVROS 2.16.0 に合わせ namespace を調整し、従来の topic prefix を維持。
GCS UDP 14551/14552/14553 は container eth0 の tcpdump で設定先への送信をそれぞれ確認。受信PCでの Mission Planner 操作・映像表示は未確認。
Gazebo に geometry 読み込みエラーなし。OBJ material / EGL / Qt 警告はありましたが3カメラは正常に描画。rosdep の gz-sim8 定義警告は APT 導入済み gz-harmonic により充足され、plugin build は成功。

判定: **PORTABLE_MULTI_ASV_READY**

検証後は portable project のみ down。旧構成の起動を維持するため元の4 image タグを旧 image に戻し、検証済み新 image は `portable-verified-20261014` タグに保持しました。portable の `up --build` は build cache を使って所定タグに新 image を配置します。

## Google Drive 同期先

指定 `~/gdrive` は検証時に通常の ext4 ディレクトリで、Drive の mount や rclone mount プロセスはありません。指定ローカルパスへのコピーは rsync -a（--delete なし）で成功しましたが、Google Drive クラウドへの反映は未確認です。mount が提供されないためクラウド同期は未実行です。

Drive mount を準備した後に実行する手動コマンド（--delete なし）:

```bash
mkdir -p ~/gdrive/shishigawa_world/gazebo_asv_multi_portable
rsync -a --exclude='__pycache__/' --exclude='*.pyc' \
  ~/Docker_ws/gazebo_asv_multi_portable/ \
  ~/gdrive/shishigawa_world/gazebo_asv_multi_portable/
```

## 検証済み image ID

- `asv-gazebo-multi:harmonic`: `sha256:1a725e8d111498693e98d9aff5b0afd58aabd1b2d9d458bd04c2e1423c997020`
- `asv-ardupilot-sitl-multi:latest`: `sha256:9f932be4b3c8a65fb52611a1708f13127a4aacb28fc6c39ea2dccb6bd1d414bd`
- `asv-mavros-multi:humble`: `sha256:ca4fc31e90402857159597b4e9e208e3e03b1e47bea45ad384ec17e5ef89a466`
- `asv-multi-camera-streamer:humble`: `sha256:b57332ca6356968dda3a80b0a7bb4ae84049ede3a1ae7c4b7454f30a92bda178`

## 移植用 archive

`~/Docker_ws/gazebo_asv_multi_portable.tar.gz` を作成。Docker image、巨大ログ、cache、build 生成物は含みません。対応する `.tar.gz.sha256` を併記。

## ノートPC向け PRIME 設定追加

Gazebo service に NVIDIA PRIME offload の2環境変数を追加。compose config と portable QA は再確認。image / world / model の変更なし。対象ノートPCでの renderer と性能改善は未確認。先の runtime 検証は本変更前の結果です。
