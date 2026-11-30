# AtCoder → Notion 同期

精進は従来どおり。AtCoderへの提出を正とし、GitHubの保存コードからACを推測しない。

## 初期設定

1. https://www.notion.so/my-integrations で内部インテグレーションを作成し、コンテンツの読み取り・更新権限を設定する。
2. Notionの精進・問題管理DBでインテグレーションを接続する。
3. GitHubの Settings → Secrets and variables → Actions に以下の Repository secrets を登録する。
   - NOTION_TOKEN: インテグレーションのトークン
   - NOTION_DATA_SOURCE_ID: 精進・問題管理DBのデータソースID（database IDとは異なる。Notion APIの database retrieve response の data_sources を参照）
4. PRをマージ後、Actions → AtCoder weekly sync → Run workflow で dry_run=true のまま試す。
5. ログを確認し、dry_run=false で実際に同期する。

トークンはコミットしない。IDもSecretsで管理する。定期実行は日曜19時JST（UTC 10時、GitHub側の遅延あり）。

## 動作

- 全提出の取得（500件ずつ、1.1秒以上のアクセス間隔、IDで重複排除）
- 全問題の推定Difficultyおよび名称を取得
- DB内の問題URLで照合し、Difficulty・名称・AC確認チェックボックスのみ更新
- 元の状態、初見自力AC、メモ、予定日、復習日は変更しない
- AC確認は公開提出のAC有無であり、自力ACや解説利用は判定しない
- 直近7日の初AC・累計AC・Difficulty帯の集計をActionsの実行サマリーへ出力
- 新規DB行は作らない。次週の問題選定やNotion本文の週報は別途行う。

## ローカル確認

Python 3.12、外部ライブラリ不要。

```sh
python -m unittest discover -s scripts -p 'test_*.py'
python scripts/sync_notion.py --dry-run
```

環境変数にトークンとデータソースIDを設定すると、dry-runでもDBを読み取り更新予定件数を表示する。書き込みは行わない。

APIエラー時は失敗として終了する。部分更新後の再実行は安全な設計だが、API連携の実機確認は初回dry-runで行う。

API仕様: https://github.com/kenkoooo/AtCoderProblems/blob/main/doc/api.md
