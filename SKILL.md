---
name: mywant-gmail-mark-read-plugin
description: list-unread-gmail で取得した番号を指定してGmailメールを既読にし、結果をJSONで返す。メールを既読にしたいときに使用する。mywant-gmail-list-unread-plugin を先に実行しておく必要がある。
compatibility:
  python: ">=3.10"
  requires:
    - playwright (sync_api)
    - Chrome with remote debugging on port 9222
    - /tmp/gmail_unread_list.json (mywant-gmail-list-unread-plugin の出力)
metadata:
  output-format: json
  json-schema: see "出力JSON形式" section below
---

## 使い方

```bash
python3 "${CLAUDE_SKILL_DIR}/main.py" <番号>
```

`<番号>` は `mywant-gmail-list-unread-plugin` が返した `emails[n].no` の値。

例:
```bash
python3 "${CLAUDE_SKILL_DIR}/main.py" 3
```

## 出力JSON形式

```json
{
  "marked_no": 3,
  "subject": "件名",
  "sender": "送信者名",
  "date": "4月11日"
}
```

### フィールド説明

| フィールド | 型 | 説明 |
|---|---|---|
| `marked_no` | integer | 既読にしたメールの番号 |
| `subject` | string | 既読にしたメールの件名 |
| `sender` | string | 既読にしたメールの送信者名 |
| `date` | string | 既読にしたメールの受信日 |

### エラー時

```json
{ "error": "メールリストが見つかりません。先に list-unread-gmail を実行してください。" }
```
