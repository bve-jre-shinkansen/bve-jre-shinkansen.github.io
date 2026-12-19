# 差し替え箇所一覧

公開前・公開時に確認または差し替えが必要な箇所です。サイト上では未確定の値を点線枠の「未定／TBD」で表示しています。

## 公開時に必ず入れるもの

| 項目 | 場所 | 現在の値 |
|---|---|---|
| ダウンロード URL | `src/_data/releases.json` → `download.standard.url` | `null`（ボタンは「ダウンロード（URL未設定）」の無効表示。サイト公開前に必ず入れる） |
| ファイルサイズ | 同 `download.standard.size` | `null`（未定） |
| SHA-256 | 同 `download.standard.sha256` | `null`（未定） |
| 公開状態 | 同 `status` | `released`（サイトとβ版を同日 2026-12-24 に公開するため、最初から「公開」表記にしている。次回以降、事前告知したい版は `planned` にすると「公開予定」表記になる） |
| 公開 URL | `src/_data/site.json` → `url` | `https://bve-jre-shinkansen.github.io`（リポジトリ bve-jre-shinkansen/bve-jre-shinkansen.github.io） |

## 内容の確認をお願いしたいもの

| 項目 | 場所 | 内容 |
|---|---|---|
| 駅の営業キロ | `src/_data/stations.json` | 18.5 / 41.8 / 59.4 / 84.2 は README に記載がなく、一般公表値（東京起点の差）を使用。路線図の駅位置もこの値で決まる |
| N編成の紺 | `src/assets/css/site.css` `--livery-e2n-navy: #1A2B5D` | スクリーンショットから採色。候補色5色には含まれない |
| 上越新幹線の色 | `site.css` `--route-joetsu` | 仮に 200系の `#008000` |
| 制作協力の分野の説明 | `src/ja/contribute.njk` ほか | 表の右列（各分野の例）は依頼書の分野名から補った説明 |
| ATC 現示の例 | `src/en/driving-guide.njk`「About the ATC」 | 英語版のみ、アナログATCの仕組みの説明として 260/240/210/160/110/30 km/h の例を追加（ATCFS 設定の現示値に基づく） |

## 動作確認の記録

| 環境 | 内容 |
|---|---|
| OpenBVE | 2026年12月18日時点の最新版で読み込み・走行を確認（作者。DDS 再変換後）。継続的な確認は行っていない。動作環境ページに記載 |
| ギャラリー画像 | BVE Trainsim 6／BveLightUE／OpenBVE の画面を掲載。撮影環境は gallery.json の sim で管理し、キャプションの下に表示 |

## 縦断面図

| 項目 | 内容 |
|---|---|
| データ | `src/_data/profile.json`。配布用 Build 2026-12-16 の Map から `tools/build_profile.py` で生成 |
| 原点 | 距離程 109,800 m を高崎（0 km）とみなしている（長野の停止位置 227,200 m − 117.4 km）。駅の位置は stations.json の営業キロで描画 |
| 文中の数値 | 「30‰が約21 km」「軽井沢まで約830 m」「最高地点 標高約946 m」はこのデータからの計算値。線形を変えたら見直す |
| 最高地点の標高 | 高低差＋`railAnchor`（108.25 m、国土地理院 DEM との照合による推定のレール面標高）。実測標高での確認ではない。図の注記にもそう書いている |

## 画像

| 項目 | 場所 | 内容 |
|---|---|---|


| 項目 | 場所 | 内容 |
|---|---|---|
| スクリーンショット | `src/assets/img/screens/` | 提供の8枚（NC と長野新幹線車両センターは同一画像のため1枚）。BVE のタイトルバーを切り落として WebP 化 |
| LED 表示「あさま」 | `src/assets/img/led-asama.webp`, `led-asama-384.webp` | 提供画像の上半分（表示器部分）を切り出し |
| OGP 画像 | `src/assets/img/og-default.jpg` | 軽井沢の画面から 1200×630 で切り出し |
| ファビコン | `src/assets/img/favicon.svg` | 仮（チャコール地に赤帯と紺）。差し替え可 |
| ギャラリーの未提供分類 | `src/_data/gallery.json` | 上越新幹線・制作過程・BveLightUE・OpenBVE の画像はまだない（選ぶと「まだありません」と表示） |

## 将来追加するもの

| 項目 | 場所 |
|---|---|
| 広告・アフィリエイト | `site.json` の `ads.enabled`、`src/_includes/partials/ad-slot.njk` |
| 独自ドメイン | `src/static/CNAME` を作成、`deploy.yml` の `PATH_PREFIX` を `/` に |
| フォントの自前ホスト | `site.json` の `fonts` を自前の CSS に差し替え（現在は jsDelivr） |

## 3Dモデル（ホームの「運転するダイヤ」）
- `src/assets/models/e2-n.glb` は配布データの E2-0（E223-0.x・E226-100.x、寝台急行銀河81号氏モデリング／F81_tec200氏テクスチャ）を `tools/x2glb.py` で変換したもの。
- 【要確認】Webサイトでの3D表示（GLBとしての再配布にあたる）について両氏の了承を得てから公開すること。了承が得られない場合は `ja/index.njk`・`en/index.njk` の `{% include "partials/dia.njk" %}` を `sheet.njk` に戻す。
- 静止画フォールバック: `src/assets/img/e2-n-still.webp`（WebGL が使えない環境・読み込み前に表示）。
