# mdnyn.github.io

Source for <https://mdnyn.github.io>: security advisories and CVE analysis.

Plain Jekyll with a small hand-written theme (`_layouts`, `_includes`, `assets/css/style.scss`).
Posts live in `_posts/`, their figures in `assets/img/posts/<slug>/`, referenced through the post's
`media_subpath` front matter. GitHub Actions builds and deploys on every push to `main`.
