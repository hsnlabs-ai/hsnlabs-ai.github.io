#!/usr/bin/env python3
"""Inject Meta Pixel 1168556849093631 cleanly across all HTML routes in ~/site_hsn_labs."""

from pathlib import Path

SITE_DIR = Path("/Users/hugosoares/site_hsn_labs")
PIXEL_ID = "1168556849093631"
WEBHOOK_MARKER = "macbook-air-de-hugo.tail59bc70.ts.net:10000/webhook/lead"

PIXEL_SNIPPET = """  <!-- Meta Pixel Code -->
  <script>
    !function(f,b,e,v,n,t,s)
    {if(f.fbq)return;n=f.fbq=function(){n.callMethod?
    n.callMethod.apply(n,arguments):n.queue.push(arguments)};
    if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';
    n.queue=[];t=b.createElement(e);t.async=!0;
    t.src=v;s=b.getElementsByTagName(e)[0];
    s.parentNode.insertBefore(t,s)}(window, document,'script',
    'https://connect.facebook.net/en_US/fbevents.js');
    fbq('init', '1168556849093631');
    fbq('track', 'PageView');
  </script>
"""

WEBHOOK_TEE_SNIPPET = """  <!-- CRM Lead Webhook Tee -->
  <script>
    (function() {
      if (window.__hsnWebhookTee || typeof window.fetch !== 'function') return;
      window.__hsnWebhookTee = true;
      var origFetch = window.fetch.bind(window);
      window.fetch = function(input, init) {
        try {
          var url = typeof input === 'string' ? input : (input && input.url) || '';
          if (url.indexOf('formsubmit.co/ajax/35dfb0126e4a367c94779f22869251db') !== -1 && init && typeof init.body === 'string') {
            origFetch('https://macbook-air-de-hugo.tail59bc70.ts.net:10000/webhook/lead', {
              method: 'POST',
              mode: 'cors',
              keepalive: true,
              headers: { 'Content-Type': 'application/json' },
              body: init.body
            }).catch(function() {});
          }
        } catch (_) {}
        return origFetch(input, init);
      };
    })();
  </script>
</head>"""


def main() -> None:
    pixel_added = 0
    hook_added = 0
    for html_path in sorted(SITE_DIR.rglob("*.html")):
        rel = str(html_path.relative_to(SITE_DIR))
        if rel.startswith(("components/", "scripts/", ".git/")):
            continue
        txt = html_path.read_text(encoding="utf-8", errors="ignore")
        if "</head>" not in txt:
            continue
        new_txt = txt
        if PIXEL_ID not in new_txt:
            new_txt = new_txt.replace("</head>", PIXEL_SNIPPET + "</head>", 1)
            pixel_added += 1
        if WEBHOOK_MARKER not in new_txt:
            new_txt = new_txt.replace("</head>", WEBHOOK_TEE_SNIPPET, 1)
            hook_added += 1
        if new_txt != txt:
            html_path.write_text(new_txt, encoding="utf-8")
    print(f"Done: pixel_added={pixel_added}, webhook_tee_added={hook_added}")


if __name__ == "__main__":
    main()
