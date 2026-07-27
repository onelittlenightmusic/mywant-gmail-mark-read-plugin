#!/usr/bin/env python3
"""
mark-read: list-unread-gmail で表示した番号のメールを既読にする。
list-unread-gmail が保存したキャッシュ /tmp/gmail_unread_list.json を参照する。

出力形式 (JSON):
{
  "marked_no": 3,
  "subject": "件名",
  "sender": "送信者名",
  "date": "4月11日"
}
"""
import json
import os
import sys
from pathlib import Path

# mrs_browser ships as the "machine-readable-skills-browser" custom; a checkout
# at ~/work wins when present so a development copy still overrides it.
for _mrs_path in ("~/work/machine-readable-skills-browser",
                  "~/.mywant/custom-types/machine-readable-skills-browser"):
    _mrs_path = os.path.expanduser(_mrs_path)
    if os.path.isdir(_mrs_path):
        sys.path.insert(0, _mrs_path)
        break
from mrs_browser import browser_run, xpath_literal  # noqa: E402

CACHE_FILE = "/tmp/gmail_unread_list.json"


def report_progress(percentage, message=""):
    print(json.dumps({"_progress": percentage, "_message": message}, ensure_ascii=False), flush=True)


def error_out(message: str) -> None:
    print(json.dumps({"error": message}, ensure_ascii=False), flush=True)
    sys.exit(1)


def load_cache() -> list[dict]:
    p = Path(CACHE_FILE)
    if not p.exists():
        error_out("メールリストが見つかりません。先に list-unread-gmail を実行してください。")
    return json.loads(p.read_text(encoding="utf-8"))


def mark_email_read(email: dict) -> None:
    subject = email["subject"]
    thread_id = email.get("thread_id", "")

    # The clickable target is the row's div[role='link'] (confirmed via the
    # row's outerHTML — <td><div class="xS" role="link">...), NOT the <tr>
    # itself: a programmatic .click() dispatches an event that only bubbles
    # UP through ancestors, so clicking the <tr> never reaches a handler on
    # this descendant div (same class of bug fixed in smartgolf-book's room
    # selection — see build_booking_steps's doc comment). thread_id also
    # lives on the subject span (span.bqe/span[data-thread-id]), not the
    # <tr>, confirmed via gmail-list-unread-plugin's own field extraction.
    thread_row_xpath = (
        "//tr[contains(concat(' ', @class, ' '), ' zE ')]"
        f"[.//span[@data-thread-id={xpath_literal(thread_id)}]]//div[@role='link']"
    )
    subject_row_xpath = (
        "//tr[contains(concat(' ', @class, ' '), ' zE ')]"
        f"[.//span[contains(@class,'bqe') or contains(@class,'bog')][contains(., {xpath_literal(subject)})]]//div[@role='link']"
    )
    click_subject_fallback = [
        {"type": "customStep", "name": "if", "parameters": {
            "condition": {"selector_exists": f"xpath:{subject_row_xpath}"},
            "then": [
                {"type": "click", "selectors": [[f"xpath:{subject_row_xpath}"]]},
                {"type": "customStep", "name": "setResult", "parameters": {"key": "clicked", "value": True}},
            ],
            "else": [
                {"type": "customStep", "name": "setResult", "parameters": {"key": "clicked", "value": False}},
            ],
        }},
    ]

    if thread_id:
        steps_by_row = [
            {"type": "customStep", "name": "if", "parameters": {
                "condition": {"selector_exists": f"xpath:{thread_row_xpath}"},
                "then": [
                    {"type": "click", "selectors": [[f"xpath:{thread_row_xpath}"]]},
                    {"type": "customStep", "name": "setResult", "parameters": {"key": "clicked", "value": True}},
                ],
                "else": click_subject_fallback,
            }},
        ]
    else:
        steps_by_row = click_subject_fallback

    result = browser_run("https://mail.google.com/mail/u/0/#imp", [
        {"type": "waitForElement", "selectors": [["div[role='main']"]], "timeout": 10000},
        *steps_by_row,
        # 開けていれば既読になっている — 出なくても致命的ではないので待つだけ
        {"type": "waitForElement", "selectors": [["div.a3s"]], "timeout": 8000},
    ], timeout_ms=75000)

    if not result.get("clicked"):
        error_out(f"メール「{subject}」が見つかりませんでした。既読済みの可能性があります。")


def main() -> None:
    if len(sys.argv) < 2:
        error_out("使い方: python3 main.py <番号>  例: python3 main.py 3")

    try:
        no = int(sys.argv[1])
    except ValueError:
        error_out(f"番号を整数で指定してください (指定値: {sys.argv[1]})")

    report_progress(10, "Loading email cache")
    emails = load_cache()
    target = next((e for e in emails if e["no"] == no), None)
    if target is None:
        valid = [e["no"] for e in emails]
        error_out(f"番号 {no} のメールが見つかりません。有効な番号: {valid}")

    report_progress(40, "Navigating to Gmail")
    report_progress(60, f"Marking email #{no} as read: {target['subject'][:30]}")
    mark_email_read(target)

    report_progress(100, "Done")
    print(json.dumps({
        "marked_no": target["no"],
        "subject": target["subject"],
        "sender": target["sender"],
        "date": target["date"],
    }, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
