# bookmark-audit

Audit exported browser bookmark HTML for duplicate links, missing titles and malformed URLs.

## Features

- Reads standard browser bookmark HTML exports
- Finds duplicate URLs, malformed/non-web URLs and empty titles
- Can export a cleaned HTML bookmark file
- Never visits bookmarked sites or sends data anywhere

## Usage

```bash
python3 main.py bookmarks.html --json --clean bookmarks-clean.html
```

Python 3.10+; standard library only.

## Self-test

```bash
python3 main.py --self-test
```

The self-test uses synthetic input and does not access personal files.

## Layout

- `main.py` — application and self-test.
- `assets/flow.svg` — animated project mark.
- `LICENSE` — MIT.

## License

MIT. See [LICENSE](LICENSE).
