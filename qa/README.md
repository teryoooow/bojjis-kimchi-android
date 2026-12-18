# QA — Bojji's Kimchi (Native Android App)

Maestro E2E flows and test plan for `com.bojjis.kimchi.app`.

## Layout

```
qa/
├── .maestro/
│   └── flows/            # Maestro YAML flows (appId: com.bojjis.kimchi.app)
│       ├── 01-launch-menu.yaml
│       ├── 02-order-kimchi.yaml
│       ├── 03-order-fried-rice-extras.yaml
│       ├── 04-order-grand-total.yaml
│       ├── 05-persistence.yaml
│       └── 06-contact.yaml
├── test-plan.md          # Scope, expected values, traceability, manual checks, risks
├── validate-syntax.sh    # Syntax-checks all flows via `maestro check-syntax`
└── README.md
```

## Prerequisites

- Android device `R5CX52F15BX` connected and authorised (`adb devices`).
- Debug build of the app installed with appId `com.bojjis.kimchi.app`.
- Maestro 2.12.1 on PATH.

## Syntax-check the flows

```bash
bash qa/validate-syntax.sh
```

Loops `maestro check-syntax` over every `qa/.maestro/flows/*.yaml`, prints
`OK`/`FAIL` per file and a `checked / failed` summary, and exits non-zero if any
flow fails.

## Run the flows

Run all flows (directory):

```bash
maestro --udid R5CX52F15BX test qa/.maestro/flows
```

Run a single flow:

```bash
maestro --udid R5CX52F15BX test qa/.maestro/flows/02-order-kimchi.yaml
```

> Note: flows `01`–`04` and `06` launch with `clearState: true` (fresh state).
> `05-persistence.yaml` intentionally restarts **without** clearing state to
> verify `SharedPreferences` persistence.

## Notes on selectors

- **ids** are matched as regex full-match, so every id selector uses a `.*`
  prefix (e.g. `id: '.*nav_order'`) to be robust against Android
  `package:id/name` resource-id prefixes.
- **text** is regex full-match: exact strings use the literal text; partial or
  multi-line matches use `.*` (single-line) or `[\s\S]*` (across newlines) and
  escape regex metacharacters (`\\(`, `\\.`, `\\+`).
- `sleep` is not used; waits rely on `assertVisible`, `scrollUntilVisible`, and
  `waitForAnimationToEnd`.
- Contact flow asserts the external channel links but does **not** tap them
  (they leave the app).
