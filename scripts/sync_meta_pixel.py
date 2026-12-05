#!/usr/bin/env python3
"""Inject Meta Pixel 1168556849093631 cleanly across all HTML routes in ~/site_hsn_labs."""

import re
from pathlib import Path

SITE_DIR = Path("/Users/hugosoares/site_hsn_labs")
PIXEL_ID = "1168556849093631"
GOOGLE_ADS_TAG_ID = "AW-18615672138"
LINKEDIN_PARTNER_ID = "10241946"
WEBHOOK_MARKER = "macbook-air-de-hugo.tail59bc70.ts.net:10000/webhook/lead"
ATTR_MARKER = "__hsnAttr"
OLD_TEE_RE = re.compile(r"  <!-- CRM Lead Webhook Tee -->\s*<script>.*?</script>\s*</head>", re.S)

# Dynamic first/third-party analytics tags (GTM/LinkedIn) are served without static SRI because vendor bundles mutate on publish.
GOOGLE_ADS_TAG_SNIPPET = """  <!-- Google Tag (Google Ads AW-18615672138) -->
  <script async src="https://www.googletagmanager.com/gtm.js?id=AW-18615672138"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function(){window.dataLayer.push(arguments);};
    window.gtag('js', new Date());
    window.gtag('config', 'AW-18615672138');
  </script>
"""

LINKEDIN_INSIGHT_SNIPPET = """  <!-- LinkedIn Insight Tag (10241946) -->
  <script type="text/javascript">
    _linkedin_partner_id = "10241946";
    window._linkedin_data_partner_ids = window._linkedin_data_partner_ids || [];
    window._linkedin_data_partner_ids.push(_linkedin_partner_id);
  </script>
  <script type="text/javascript">
    (function(l) {
      if (!l){window.lintrk = function(a,b){window.lintrk.q.push([a,b]);};window.lintrk.q=[];}
      var s = document.getElementsByTagName("script")[0];
      var b = document.createElement("script");
      b.type = "text/javascript";b.async = true;
      b.src = "https://snap.licdn.com/li.lms-analytics/insight.min.js";
      s.parentNode.insertBefore(b, s);
    })(window.lintrk);
  </script>
"""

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
      var keys = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'gclid', 'li_fat_id', 'fbclid'];
      try {
        var qs = new URLSearchParams(window.location.search);
        var saved = JSON.parse(sessionStorage.getItem('__hsnAttr') || '{}');
        var changed = false;
        keys.forEach(function(k) {
          var v = qs.get(k);
          if (v) { saved[k] = v; changed = true; }
        });
        if (changed) sessionStorage.setItem('__hsnAttr', JSON.stringify(saved));
      } catch (_) {}
      if (window.__hsnWebhookTee || typeof window.fetch !== 'function') return;
      window.__hsnWebhookTee = true;
      var origFetch = window.fetch.bind(window);
      window.fetch = function(input, init) {
        try {
          var url = typeof input === 'string' ? input : (input && input.url) || '';
          if (url.indexOf('formsubmit.co/ajax/35dfb0126e4a367c94779f22869251db') !== -1 && init && typeof init.body === 'string') {
            var payload = JSON.parse(init.body);
            var attr = JSON.parse(sessionStorage.getItem('__hsnAttr') || '{}');
            Object.keys(attr).forEach(function(k) {
              if (!payload[k]) payload[k] = attr[k];
            });
            origFetch('https://macbook-air-de-hugo.tail59bc70.ts.net:10000/webhook/lead', {
              method: 'POST',
              mode: 'cors',
              keepalive: true,
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify(payload)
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
    gads_added = 0
    linkedin_added = 0
    hook_added = 0
    hook_updated = 0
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
        if GOOGLE_ADS_TAG_ID not in new_txt:
            new_txt = new_txt.replace("</head>", GOOGLE_ADS_TAG_SNIPPET + "</head>", 1)
            gads_added += 1
        if LINKEDIN_PARTNER_ID not in new_txt:
            new_txt = new_txt.replace("</head>", LINKEDIN_INSIGHT_SNIPPET + "</head>", 1)
            linkedin_added += 1
        if WEBHOOK_MARKER not in new_txt:
            new_txt = new_txt.replace("</head>", WEBHOOK_TEE_SNIPPET, 1)
            hook_added += 1
        elif ATTR_MARKER not in new_txt and OLD_TEE_RE.search(new_txt):
            new_txt = OLD_TEE_RE.sub(lambda _m: WEBHOOK_TEE_SNIPPET, new_txt, count=1)
            hook_updated += 1
        if new_txt != txt:
            html_path.write_text(new_txt, encoding="utf-8")
    print(f"Done: pixel_added={pixel_added}, gads_added={gads_added}, linkedin_added={linkedin_added}, webhook_tee_added={hook_added}, webhook_tee_updated={hook_updated}")


if __name__ == "__main__":
    main()
