# Rivers and Lakes

Anglické články o myšlienkach, na ktorých stoja wuxia a xianxia príbehy.

## Prvé spustenie

1. **Settings → Pages → Source:** vyber **GitHub Actions**.
2. **Add file → Create new file**, ako názov zadaj `.github/workflows/feed.yml`, vlož obsah nižšie a daj **Commit changes**.
3. V záložke **Actions** počkaj na zelený beh.

Web bude na `https://UCET.github.io/NAZOV-REPA/`, RSS na `https://UCET.github.io/NAZOV-REPA/feed.xml`.

```yaml
name: Build site and feed

on:
  push:
    branches: [main]
  schedule:
    - cron: "17 4-8 * * 1,4"
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: false

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - id: pages
        uses: actions/configure-pages@v5
      - run: pip install markdown
      - run: python build.py "${{ steps.pages.outputs.base_url }}"
      - uses: actions/upload-pages-artifact@v3
        with:
          path: _site

  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - id: deployment
        uses: actions/deploy-pages@v4
```

## Ako to funguje

- Články sú v priečinku `articles`. Riadok `publish:` určuje, kedy sa článok objaví (slovenský čas).
- Web sa zostavuje v pondelok a vo štvrtok ráno niekoľkokrát po sebe, lebo GitHub plánované behy občas oneskorí. Zostaví sa aj po každom nahratí súborov.
- Poradie série určuje dátum v `publish:`, nie číslo v názve súboru. To je len poradie, v akom články vznikli.
- Nový článok stačí nahrať do `articles`. Netreba meniť nič iné.
- Ak v repe 60 dní nič nepribudne, GitHub plánované behy vypne. V záložke Actions sa dajú znova zapnúť.
