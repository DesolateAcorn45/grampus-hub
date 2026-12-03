# GRAMPUS HUB v0.2 — 非公式ファンサイト
2026-12-03 更新基盤版。初期版のニュース6件・試合42件・選手27名・順位20クラブを継承。新規ニュースの事実確認・追加は今回未実施。リアルタイム更新ではありません。

## 閲覧・編集
- `index.html` は閲覧用（ビルド済み）、`editor.html` は管理者がローカルで開く登録用。公開サイトには登録画面を配置しない。
- 管理者は出典を目視確認し、独自の見出し・要約、発表日・確認日、カテゴリ、公式発表/報道/未確認の区分、URLを登録。訂正時は記事のIDと理由を入力。
- 出力したJSONを `updates/` に新規追加。ファイル名は日時順。古いファイルを上書きしない。公開リポジトリなので個人情報・非公開原稿・秘密鍵は入れない。
- `python update.py && python build.py` で `base-data.json` と登録履歴から再生成。`data.json` / `index.html` は生成物で直接編集しない。初期試合・選手・順位は `base-data.json` を根拠確認後に変更する。`build_data.py` は旧版の生成履歴のため削除済み。
- 同日同見出し（NFKC正規化・記号空白除去）は同じ内容なら除外、異なる内容ならエラー。別見出しの同一事件は人が判断。同じ公式トップURLの別記事は保持。訂正IDで既存のお気に入りを維持。
- 検証: `python -m unittest discover -s tests -v`。

## GitHub Pages 公開（未設定）
1. GitHubで空の公開リポジトリ `grampus-hub` を作成する。公開前に名称・権利・訂正連絡先を確認。ZIPを展開し、隠しフォルダー `.github` を含めて全ファイルを main にコミット。GitHubのWebアップロードで隠しファイルが除外される場合はGitで追加する。
2. Settings → Pages → Source を **GitHub Actions** に設定する。v0.1の「Deploy from a branch」とは異なる。
3. Actions → Validate and publish GRAMPUS HUB → Run workflow（またはmainへのpush）。検証失敗時は公開しない。成功時はPagesのURLで確認する。環境承認が必要な場合は承認する。
4. 以降は `updates/` へのJSON追加をmainにコミットすれば、テスト・再生成・Pages公開を自動実行。PRではテストのみ。公開成果物はindex.htmlのみ（管理者画面、JSON履歴、テストはPagesに含めない。ただし公開リポジトリからは閲覧可能）。
5. GitHub上での実行は未検証。GitHub Actions / Pagesの利用条件・無料枠・制限に従う。

## 許諾済みRSS（収集のみ・公開は手動承認）
`feeds.json` は空配列。許諾確認済みの実在RSSは未登録。収集は初期状態で0件。RSS 2.0対応、リダイレクト禁止、サイズ制限あり。記事本文は取得しない。許可範囲が候補見出し・URL・日付をGitHub Actions成果物に保存することを含む場合のみ有効化する。公式クラブドメインは取得禁止。入力例（架空のURL、使用しない）：
```
[{"enabled":false,"permissionConfirmed":false,"permissionNote":"許諾の範囲・確認日を記録","permissionUrl":"https://example.org/terms","name":"例","url":"https://example.org/feed"}]
```
`python collect.py` で候補を `rss-candidates.json` に出力。GitHub Actionsの Collect approved RSS candidates は日本時間7:17・19:17頃（遅延あり）および手動で起動。候補は成果物に保存されるだけで、公開サイト・登録履歴に反映しない。公開リポジトリの成果物は第三者が閲覧できる場合がある。候補を確認して editor.html から独自記事を登録する。候補収集はタイトルのクラブ関連性でフィルターしないので、対象チームの記事は人が選ぶ。

## 運営上の制約
クラブ公式規約 https://nagoya-grampus.jp/about/ は自動取得を禁止し、リンクはトップページを求めている。転載・ロゴ・写真・記事本文の使用なし。掲載情報の正確性・法的利用可否は管理者が確認する。速報、RSSの実通信、Pagesの本番公開、最新試合結果の補完、PWA、会員登録は未実施。初期データの順位は2026-11-29 18:15時点。カレンダーリンクは予定作成画面を開くだけで、自動保存・自動変更はしない。お気に入りは端末内保存のみ。
