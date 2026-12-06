# Deploy a static HTML site to GitHub Pages

This guide publishes the SQL practice site from the `paramraghavan/sparksql-awsglue` repository. GitHub Pages serves the two files in `help/sql`, and the browser runs SQLite through WebAssembly.

**Site URL:** [SQL Practice](https://paramraghavan.github.io/sparksql-awsglue/)

## 1. Put the site files together

In the repository you want to publish, keep the HTML and its downloadable database in the same directory.

```text
sparksql-awsglue/
├── .github/
│   └── workflows/
│       └── sql-practice-pages.yml
└── help/
    └── sql/
        ├── index.html
        └── sql_practice.db
```

Use a relative link such as `href="sql_practice.db"` in the HTML so the download works under the repository’s Pages URL. The workflow uploads the contents of `help/sql`, so its `index.html` becomes the home page at `/sparksql-awsglue/`.

## 2. Add the workflow

In `sparksql-awsglue`, create or update `.github/workflows/sql-practice-pages.yml` with the workflow below. The `upload` job validates and packages the two files. The `deploy` job waits for `upload` and publishes the resulting artifact. [GitHub Pages custom workflow guide](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)

```yaml
name: Publish SQL practice

on:
  push:
    branches: [main]
    paths:
      - help/sql/**
      - .github/workflows/sql-practice-pages.yml
  workflow_dispatch:

concurrency:
  group: github-pages
  cancel-in-progress: false

jobs:
  upload:
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    permissions:
      contents: read
      pages: read
    steps:
      - uses: actions/checkout@v6
        with:
          persist-credentials: false
      - name: Verify SQL practice files
        shell: bash
        run: |
          shopt -s dotglob nullglob
          files=(help/sql/*)
          if [[ ${#files[@]} -ne 2 ]]; then
            echo "::error::help/sql must contain exactly index.html and sql_practice.db."
            exit 1
          fi

          for file in help/sql/index.html help/sql/sql_practice.db; do
            if [[ ! -f "$file" || ! -s "$file" || -L "$file" ]]; then
              echo "::error::Missing or invalid file: $file"
              exit 1
            fi
          done
      - uses: actions/configure-pages@v5
      - uses: actions/upload-pages-artifact@v4
        with:
          path: help/sql

  deploy:
    needs: upload
    runs-on: ubuntu-latest
    permissions:
      pages: write
      id-token: write
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v4
```

## 3. Enable GitHub Pages

1. Open [the repository’s Pages settings](https://github.com/paramraghavan/sparksql-awsglue/settings/pages).
2. Under **Build and deployment → Source**, select **GitHub Actions**.
3. Use the workflow from step 2. If GitHub offers workflow templates, you can skip them. [Configure a Pages publishing source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

## 4. Commit and deploy

From the root of the **`sparksql-awsglue`** repository, review the changes and commit the three deployment files.

```bash
git status --short
git add -- .github/workflows/sql-practice-pages.yml help/sql/index.html help/sql/sql_practice.db
git diff --cached --stat -- .github/workflows/sql-practice-pages.yml help/sql
git commit -m "Publish SQL practice with GitHub Pages" -- \
  .github/workflows/sql-practice-pages.yml help/sql/index.html help/sql/sql_practice.db
```

Push the commit to `main`, or push a feature branch and merge it through a pull request if `main` requires one. A push to `main` that changes the workflow or files under `help/sql` starts the deployment automatically.

To start a fresh run from code that is already on `main`, open [Actions → Publish SQL practice](https://github.com/paramraghavan/sparksql-awsglue/actions/workflows/sql-practice-pages.yml). Choose **Run workflow**, select **main**, then click **Run workflow** again. [Run a workflow manually](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow)

## 5. Verify the site

1. In **Actions**, open the latest run and confirm that both **upload** and **deploy** succeeded.
2. Open [SQL Practice](https://paramraghavan.github.io/sparksql-awsglue/). Click **Practice SQL**, then **Run SQL**. The starter query should return eight employee rows.
3. Under **Database options**, click **Download sample database** and check that it downloads `sql_practice.db`.

## If deployment fails

- **“No artifacts named github-pages”** — Check whether the upload job succeeded and the run lists a `github-pages` artifact. A deploy step that runs immediately after upload can miss a newly uploaded artifact. Keep upload and deploy in separate jobs with `needs: upload`. Start a fresh workflow run from **Actions → Run workflow** so the upload has its own run and artifact. [GitHub artifact timing issue](https://github.com/actions/deploy-pages/issues/451)
- **404 at the site URL** — Check that the deploy job succeeded and open the URL shown by the workflow’s **github-pages** environment. For this repository, the expected path is `/sparksql-awsglue/`.
- **The page loads but the database download fails** — Check that `sql_practice.db` is in `help/sql` and confirm that the download link uses the relative path `sql_practice.db`.
