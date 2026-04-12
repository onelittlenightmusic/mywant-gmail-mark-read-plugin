# mywant-gmail-mark-read-plugin

MyWant custom type plugin for marking Gmail emails as read.

## Installation

```bash
cd ~/.mywant/custom-types
git clone https://github.com/onelittlenightmusic/mywant-gmail-mark-read-plugin
```

## Usage

```yaml
metadata:
  name: mark_email_3
  type: gmail_mark_read
spec:
  params:
    "no": 3
```

## Requirements

- Python 3, Playwright, Chrome with remote debugging (port 9222)
- Requires `gmail_list_unread` to have been run first
