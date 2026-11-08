# mdnyn.github.io

Source for <https://mdnyn.github.io>: security advisories and CVE analysis.

Jekyll with the Chirpy theme (gem). The only override is the home page: `_layouts/home.html` renders a
plain post list (title, date and read time, excerpt) in place of Chirpy's cards, styled at the end of
`assets/css/jekyll-theme-chirpy.scss`. Posts live in `_posts/`, their figures in
`assets/img/posts/<slug>/`, referenced through the post's `media_subpath` front matter. GitHub Actions
builds and deploys on every push to `main`.
