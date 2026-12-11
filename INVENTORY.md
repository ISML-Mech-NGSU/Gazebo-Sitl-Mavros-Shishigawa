# 旧構成の棚卸しと移植対応

調査元 compose: `~/Docker_ws/gazebo_asv_multi/compose.shishigawa.multi.yaml`。旧 compose は全10 services の実行 image のみを指定し、build 定義がありませんでした。

| 旧ホスト依存（ユーザーのホームからの表記） | 用途 | portable 版 |
|---|---|---|
| `~/Docker_ws/gazebo_asv_multi/worlds` | world assets | 必要な world のみ `./worlds` |
| `~/Docker_ws/gazebo_asv_multi/models` | ASV1/2/3 と共有 ASV mesh | `./models` |
| `~/Docker_ws/gazebo_asv_multi/worlds/shishigawa_test` | terrain / shoreline / water / structures | 必要モデルと URI closure を `./models` に集約 |
| `~/Docker_ws/gz_models` | Fuel resource mount | world の recursive URI closure に依存なし。mount 削除 |
| `~/work/shishigawa_world/evaluation/asv1_full_stack/models/asv1/model.sdf` | ASV1 model override | `./models/asv1/model.sdf` にコピー |
| `~/work/shishigawa_world/evaluation/asv1_full_stack/scripts` | SITL/MAVROS entrypoint と asv1.parm | 必要 scripts を `./scripts` にコピー |
| `/tmp/.X11-unix` | GUI socket | ホスト標準 socket として維持 |

上表で旧 compose の全 bind source を列挙しています。旧 compose のホスト固有絶対パスは portable compose から排除しました。scripts の補助検証用 probe / camera capture もコピーしています。旧 `start_asv1.sh` / `stop_asv1.sh` は単艇構成用のため不要です。

Gazebo は `docker/gazebo_multi/entrypoint.sh` から ROS Humble、`/gazebo_ws/install/setup.bash` を読み込み、ros_gz_bridge の画像 bridge 3本と `gz sim -r` を起動します。GZ_SIM_RESOURCE_PATH は `/workspace/models` のみ（image 内 overlay による plugin path は維持）。旧 inline world generator を `scripts/generate_multi_world.py` に忠実に抽出し、ASV1 の pose に対して yaw 方向の後方3m/6mへ ASV2/3 を追加します。元 world を再生成・編集せず、生成物は container の `/tmp` にのみ書き込みます。

world は `shishigawa_rectangular_water_debug.sdf`。参照する terrain view、shoreline z0、environment ENU、small wave water と ASV1/2/3、共有 asv mesh をコピーしています。geometry / texture / shader は変更せず、symlink は実ファイルに解決しました。既存 `models://` mesh URI も保持しています。

SITL は `scripts/sitl-entrypoint.sh` から `sim_vehicle.py -v Rover -f motorboat --model JSON --no-rebuild --no-mavproxy` を起動し、`scripts/asv1.parm` を使用。所在地は既存の緯度32.863811、経度129.807141です。

| 艇 | instance / SYSID | SITL TCP | Gazebo FDM UDP | MAVROS namespace | GCS UDP | camera topic | camera default destination |
|---|---|---|---|---|---|---|---|
| ASV1 | 0 / 1 | 5760 | 9002 | /asv1（topic は /asv1/mavros） | 14551 | /asv1/camera/front/image | 192.168.11.21:5600 |
| ASV2 | 1 / 2 | 5770 | 9012 | /asv2（topic は /asv2/mavros） | 14552 | /asv2/camera/front/image | 192.168.11.22:5600 |
| ASV3 | 2 / 3 | 5780 | 9022 | /asv3（topic は /asv3/mavros） | 14553 | /asv3/camera/front/image | 192.168.11.23:5600 |

ROS_DOMAIN_ID=0、NVIDIA_VISIBLE_DEVICES=all、NVIDIA_DRIVER_CAPABILITIES=compute,utility,graphics,display、QT_X11_NO_MITSHM=1、XDG_RUNTIME_DIR=/tmp/runtime-root は保持。DISPLAY は default :0 を設定可能にし、GCS の固定192.168.11.21を GCS_HOST にしました。camera の HOST/PORT、1280x720/30fps/4000kbps の既存設定は保持。

旧 Gazebo 親 `asv-gazebo-vrx:harmonic` と SITL 親 `asv-ardupilot-sitl:latest` の Dockerfile は `~/Docker_ws/gazebo_asv/docker/` にあり、その recipe / patch / runtime files を内包しました。新PC側ではこれらローカル image を事前作成する必要がありません。ArduPilot multi-instance patch と実際の旧 image の source commit は一致を確認しました。

新規 build の MAVROS 2.16.0 では plugin が mavros prefix を付加するため、portable の entrypoint は __ns を /asv1 /asv2 /asv3 に設定します。旧 script の末尾 /mavros を除き、実際の公開 topic は旧版と同じ /asvN/mavros/state に維持しています。
