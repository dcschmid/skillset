# Playwright CLI Reference

## Contents

- Core
- Navigation
- Keyboard
- Mouse
- Save as
- Tabs
- DevTools
- Sessions

Use the wrapper script (`scripts/playwright_cli.sh`) unless a Playwright CLI is
already on PATH — it resolves `$PLAYWRIGHT_CLI`, then `playwright-cli`, then a
repo launcher, and installs nothing itself:

```bash
export PWCLI="$PWD/scripts/playwright_cli.sh"
"$PWCLI" --help
```

Optional convenience alias:

```bash
alias pwcli="$PWCLI"
```

## Core

```bash
pwcli open https://example.com
pwcli close
pwcli snapshot
pwcli click e3
pwcli dblclick e7
pwcli type "search terms"
pwcli press Enter
pwcli fill e5 "user@example.com"
pwcli drag e2 e8
pwcli hover e4
pwcli select e9 "option-value"
pwcli upload ./document.pdf
pwcli check e12
pwcli uncheck e12
pwcli eval "document.title"
pwcli eval "el => el.textContent" e5
pwcli dialog-accept
pwcli dialog-accept "confirmation text"
pwcli dialog-dismiss
pwcli resize 1920 1080
```

## Navigation

```bash
pwcli go-back
pwcli go-forward
pwcli reload
```

## Keyboard

```bash
pwcli press Enter
pwcli press ArrowDown
pwcli keydown Shift
pwcli keyup Shift
```

## Mouse

```bash
pwcli mousemove 150 300
pwcli mousedown
pwcli mousedown right
pwcli mouseup
pwcli mouseup right
pwcli mousewheel 0 100
```

## Save as

```bash
pwcli screenshot
pwcli screenshot e5
pwcli pdf
```

## Tabs

```bash
pwcli tab-list
pwcli tab-new
pwcli tab-new https://example.com/page
pwcli tab-close
pwcli tab-close 2
pwcli tab-select 0
```

## DevTools

```bash
pwcli console
pwcli console warning
pwcli requests --filter "/api/"   # numbered; add --static for assets, --all across navigations
pwcli request 3                  # full details of request 3 (also request-headers, response-body)
pwcli run-code "await page.waitForTimeout(1000)"
pwcli tracing-start
pwcli tracing-stop
```

## Emulation and state

```bash
pwcli open https://example.com --browser firefox --device "iphone 15"   # or --mobile
pwcli set-color-scheme dark
pwcli set-reduced-motion reduce
pwcli network-state-set offline
pwcli state-save auth.json      # keep login state out of the repository
pwcli state-load auth.json
pwcli find "Add to cart"        # search the snapshot instead of reading all of it
```

`open` also takes `--headed`, `--persistent` and `--profile <dir>`. Headless sessions shut down
after an hour without commands (`--idle-timeout 0` disables it).

## Sessions

Use a named session to isolate work (`-s=<name>` is the short form; `pwcli list` shows open sessions):

```bash
pwcli --session todo open https://demo.playwright.dev/todomvc
pwcli --session todo snapshot
```

Or set an environment variable once:

```bash
export PLAYWRIGHT_CLI_SESSION=todo
pwcli open https://demo.playwright.dev/todomvc
```
