# Resolve relative image paths against the post's `media_subpath` front matter, so a post can write
# ![alt](01-figure.png) and its figures live in assets/img/posts/<slug>/.

Jekyll::Hooks.register [:posts, :pages], :pre_render do |doc|
  base = doc.data["media_subpath"].to_s.sub(%r{/\z}, "")
  next if base.empty?

  doc.content = doc.content.gsub(/(!\[[^\]]*\]\()(?!https?:|\/|#)([^)\s]+)/) { "#{$1}#{base}/#{$2}" }
end
