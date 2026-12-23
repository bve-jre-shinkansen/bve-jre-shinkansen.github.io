# BVE JRE Shinkansen Project 公式サイト

公開URL: https://bve-jre-shinkansen.github.io/

GitHub Pages で公開する静的サイトのソースです。[Eleventy](https://www.11ty.dev/)（11ty）で HTML を生成します。
サーバー側の処理はありません。

- 日本語版 `/ja/`、英語版 `/en/`。ルート `/` は前回選んだ言語 → ブラウザの言語の順で振り分けます。
- 依存パッケージは Eleventy のみ。フォントは jsDelivr（Fontsource）から読み込みます。

---

## 1. 手元で確認する

Node.js 20 以上が必要です。

```
npm ci            # 初回のみ
npm run serve     # http://localhost:8080/ で確認（保存すると自動で再生成）
npm run build     # _site/ に書き出し
```

サブディレクトリ配信を手元で確かめる場合（Windows PowerShell）:

```
$env:PATH_PREFIX="/sub/"; npx eleventy   # 例。本番はルート配信なので通常は不要
```

## 2. 公開する（GitHub Pages）

1. GitHub にリポジトリを作り、このフォルダの中身を push する。
2. リポジトリの **Settings > Pages > Build and deployment > Source** を **GitHub Actions** にする。
3. **Actions タブ → Deploy to GitHub Pages → Run workflow** を押すと `.github/workflows/deploy.yml` が動き、公開される。
   - リポジトリ名が `<名前>.github.io`（現在の `bve-jre-shinkansen/bve-jre-shinkansen.github.io`）ならルート `https://<名前>.github.io/` に、それ以外は `https://<名前>.github.io/<リポジトリ名>/` に配信される。
4. `src/_data/site.json` の `url` を実際の公開 URL（末尾スラッシュなし）にする。OGP・canonical・sitemap に使われる。

### 独自ドメインに移行する場合

1. `src/static/CNAME` を作り、ドメイン名を1行書く（例 `bve-jre.example.jp`）。
2. `deploy.yml` の `PATH_PREFIX` を `/` にする。
3. `site.json` の `url` を `https://bve-jre.example.jp` にする。

---

公開前は手動実行のみにしてあり、push しても公開されません。公開後に push で自動更新したい場合は `deploy.yml` の `push:` の行のコメントを外してください。
公開を取り下げるときは Settings → Pages の「Unpublish site」を使います。

## 3. 更新手順

ほとんどの更新は `src/_data/` の JSON を編集するだけで、日英両方のページに反映されます。

| やりたいこと | 編集するファイル |
|---|---|
| 公開日・ダウンロード URL・サイズ・SHA-256 を入れる | `src/_data/releases.json` の `download.standard` |
| 新しいリリースを追加する | `releases.json` の**先頭**に1件追加（ホームのお知らせ・更新履歴・ダウンロードに反映） |
| シナリオを追加する | `scenarios.json` に1件追加し、`routes.json` の該当路線の `scenarios` に id を足す。詳細ページは `src/ja/routes/<路線>/<id>.njk` と `src/en/...` を既存ページを複製して作る |
| 路線を追加する／上越新幹線を公開する | `routes.json` の `status` を `beta` などに変更。路線ページ `src/ja/routes/joetsu.njk` を書き換える |
| 駅・営業キロを直す | `stations.json` |
| 縦断面図を作り直す（線形を変えたとき） | `python tools/build_profile.py src/_data/profile.json <配布データ>/Scenarios/JRE_Shinkansen/Map` を実行。`Hokuriku/Takasaki_Nagano.txt`・`NaganoCenter/6toK2/6toK2.txt`・`Joetsu/Omiya_Takasaki.txt` の Gradient 命令から計算する（ファイルは読むだけ） |
| クレジットを追加・修正する | `credits.json`（README と同じ順序で管理） |
| ギャラリー画像を追加する | 画像を `src/assets/img/screens/<名前>-960.webp` と `-1920.webp` の2サイズで置き、`gallery.json` の `items` に追加 |
| メニュー・フッターの項目 | `i18n.json` |
| 連絡先・外部リンク | `site.json` |
| 広告枠を有効にする | `site.json` の `ads.enabled` を `true` にし、`src/_includes/partials/ad-slot.njk` にタグを書く |

### 文章を直す

各ページは `src/ja/*.njk` と `src/en/*.njk` に対になっています。**片方を直したら、もう片方も直してください。**
利用条件（`terms.njk`）は README の文面と一致させます。英語版は日本語版の翻訳で、解釈に相違がある場合は日本語版を優先する旨を掲載しています。

### 画像を用意する

スクリーンショットは BVE のウィンドウ枠（上端のタイトルバー）を切り落とし、WebP に変換して2サイズを置きます。
Python（Pillow）での例:

```python
from PIL import Image
im = Image.open("shot.png").convert("RGB").crop((2, 40, 1918, 1018))  # 1920x1020 の BVE 画面の枠を除去
im.save("src/assets/img/screens/name-1920.webp", "WEBP", quality=80)
im.resize((960, round(im.height * 960 / im.width))).save("src/assets/img/screens/name-960.webp", "WEBP", quality=78)
```

AI 生成画像を、実際のシミュレータ画面として掲載しないでください。

---

## 4. ファイル構成

```
src/
  _data/            サイトの内容データ（JSON）
    site.json         サイト名・URL・連絡先・フォント・広告設定
    i18n.json         メニュー等の日英文言
    routes.json       路線
    scenarios.json    シナリオ
    stations.json     駅と営業キロ（路線図に使用）
    releases.json     リリース（ダウンロード・更新履歴・お知らせ）
    credits.json      使用素材・クレジット・謝辞
    gallery.json      ギャラリーの画像と分類
  _includes/
    layouts/          base.njk（全ページ共通）, page.njk（下層ページの見出し帯）
    partials/         header, footer, 路線図(line), シナリオ要約(sheet), 画像(fig), ギャラリー, クレジット, 更新履歴, 広告枠
  assets/
    css/site.css      デザインシステム（docs/DESIGN.md 参照）
    js/gallery.js     ギャラリーの絞り込み（JS なしでも全画像は表示される）
    img/              画像
  ja/ en/           各言語のページ
  index.njk         言語振り分け
  404.njk sitemap.njk robots.njk
  static/           そのままルートにコピーされるファイル（.nojekyll, CNAME など）
docs/
  DESIGN.md         デザインシステム
  REPLACEMENTS.md   差し替え箇所一覧
```

## リンクカード画像（X などに貼ったときの画像）
- ページごとの画像は `src/assets/img/og/<言語>-<ページ>.jpg`（例：`ja-download.jpg`）。GitHub のリポジトリのカードに似せた作り。
- ページのタイトルや説明文を変えたら作り直す：`npm run build` → `python tools/og/build_cards.py` → もう一度 `npm run build`。
- 画像が無いページと、ルートの `https://bve-jre-shinkansen.github.io/` は共通の `src/assets/img/og-default.jpg`（元データ `tools/og/og-default.html`）を使う。
