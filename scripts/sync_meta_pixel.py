#!/usr/bin/env python3
"""Inject Meta Pixel, Google Tag AW-18615672138, Consent Mode v2 (EEA strict / BR opt-out), LinkedIn Insight Tag & CRM Lead Webhook Tee across all HTML routes in ~/site_hsn_labs."""

import re
from pathlib import Path

SITE_DIR = Path("/Users/hugosoares/site_hsn_labs")
PIXEL_ID = "1168556849093631"
GOOGLE_ADS_TAG_ID = "AW-18615672138"
LINKEDIN_PARTNER_ID = "10241946"
WEBHOOK_MARKER = "macbook-air-de-hugo.tail59bc70.ts.net:10000/webhook/lead"
ATTR_MARKER = "__hsnAttr"
CONSENT_V2_MARKER = "Google Consent Mode v2 Regional"
OLD_TEE_RE = re.compile(r"  <!-- CRM Lead Webhook Tee -->\s*<script>.*?</script>\s*</head>", re.S)

CONSENT_V2_SNIPPET = """  <!-- Google Consent Mode v2 Regional (EEA strict, Rest-of-World opt-out) -->
  <script>
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function(){window.dataLayer.push(arguments);};
    (function() {
      var saved = null;
      try { saved = localStorage.getItem('hsn_cookie_consent'); } catch (_) {}
      var eeaState = saved === 'accepted' ? 'granted' : 'denied';
      var defaultState = saved === 'declined' ? 'denied' : 'granted';
      window.gtag('consent', 'default', {
        'region': ['AT','BE','BG','HR','CY','CZ','DK','EE','FI','FR','DE','GR','HU','IS','IE','IT','LV','LI','LT','LU','MT','NL','NO','PL','PT','RO','SK','SI','ES','SE','GB','CH'],
        'analytics_storage': eeaState,
        'ad_storage': eeaState,
        'ad_user_data': eeaState,
        'ad_personalization': eeaState,
        'wait_for_update': 500
      });
      window.gtag('consent', 'default', {
        'analytics_storage': defaultState,
        'ad_storage': defaultState,
        'ad_user_data': defaultState,
        'ad_personalization': defaultState,
        'wait_for_update': 500
      });
    })();
  </script>
"""

OLD_CONSENT_DEFAULT_RE = re.compile(
    r"(?:var savedConsent = localStorage\.getItem\('hsn_cookie_consent'\);\s*"
    r"var consentStatus = savedConsent === 'accepted' \? 'granted' : 'denied';\s*)?"
    r"gtag\('consent', 'default', \{.*?'wait_for_update': 500\s*\}\);",
    re.S,
)

NEW_CONSENT_DEFAULT_BODY = """(function() {
      var saved = null;
      try { saved = localStorage.getItem('hsn_cookie_consent'); } catch (_) {}
      var eeaState = saved === 'accepted' ? 'granted' : 'denied';
      var defaultState = saved === 'declined' ? 'denied' : 'granted';
      gtag('consent', 'default', {
        'region': ['AT','BE','BG','HR','CY','CZ','DK','EE','FI','FR','DE','GR','HU','IS','IE','IT','LV','LI','LT','LU','MT','NL','NO','PL','PT','RO','SK','SI','ES','SE','GB','CH'],
        'analytics_storage': eeaState,
        'ad_storage': eeaState,
        'ad_user_data': eeaState,
        'ad_personalization': eeaState,
        'wait_for_update': 500
      });
      gtag('consent', 'default', {
        'analytics_storage': defaultState,
        'ad_storage': defaultState,
        'ad_user_data': defaultState,
        'ad_personalization': defaultState,
        'wait_for_update': 500
      });
    })();"""

OLD_ACCEPT_RE = re.compile(
    r"if \(typeof gtag === 'function'\) \{\s*"
    r"gtag\('consent', 'update', \{\s*'analytics_storage': 'granted'\s*\}\);\s*\}",
    re.S,
)

NEW_ACCEPT_BODY = """if (typeof gtag === 'function') {
        gtag('consent', 'update', {
          'analytics_storage': 'granted',
          'ad_storage': 'granted',
          'ad_user_data': 'granted',
          'ad_personalization': 'granted'
        });
      }
      window.dataLayer = window.dataLayer || [];
      window.dataLayer.push({ 'event': 'hsn_consent_updated', 'consent_status': 'accepted' });"""

OLD_DECLINE_RE = re.compile(
    r"if \(typeof gtag === 'function'\) \{\s*"
    r"gtag\('consent', 'update', \{\s*'analytics_storage': 'denied'\s*\}\);\s*\}",
    re.S,
)

NEW_DECLINE_BODY = """if (typeof gtag === 'function') {
        gtag('consent', 'update', {
          'analytics_storage': 'denied',
          'ad_storage': 'denied',
          'ad_user_data': 'denied',
          'ad_personalization': 'denied'
        });
      }
      window.dataLayer = window.dataLayer || [];
      window.dataLayer.push({ 'event': 'hsn_consent_updated', 'consent_status': 'declined' });"""

# Dynamic first/third-party analytics tags (Google Tag/LinkedIn) are served without static SRI because vendor bundles mutate on publish.
GOOGLE_ADS_TAG_SNIPPET = """  <!-- Google Tag (Google Ads AW-18615672138) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id=AW-18615672138"></script>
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
    gads_url_fixed = 0
    consent_fixed = 0
    consent_injected = 0
    banner_updated = 0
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

        if "https://www.googletagmanager.com/gtm.js?id=AW-18615672138" in new_txt:
            new_txt = new_txt.replace(
                "https://www.googletagmanager.com/gtm.js?id=AW-18615672138",
                "https://www.googletagmanager.com/gtag/js?id=AW-18615672138",
            )
            gads_url_fixed += 1

        if "gtag('consent', 'default'" in new_txt and "'region':" not in new_txt:
            replaced, n = OLD_CONSENT_DEFAULT_RE.subn(lambda _m: NEW_CONSENT_DEFAULT_BODY, new_txt, count=1)
            if n:
                new_txt = replaced
                consent_fixed += 1
        elif "gtag('consent', 'default'" not in new_txt and CONSENT_V2_MARKER not in new_txt:
            if "<head>" in new_txt:
                new_txt = new_txt.replace("<head>", "<head>\n" + CONSENT_V2_SNIPPET.rstrip("\n"), 1)
                consent_injected += 1
            elif "<head " in new_txt:
                new_txt = re.sub(r"(<head[^>]*>)", r"\1\n" + CONSENT_V2_SNIPPET.rstrip("\n"), new_txt, count=1)
                consent_injected += 1

        acc_replaced, n_acc = OLD_ACCEPT_RE.subn(lambda _m: NEW_ACCEPT_BODY, new_txt)
        dec_replaced, n_dec = OLD_DECLINE_RE.subn(lambda _m: NEW_DECLINE_BODY, acc_replaced)
        if n_acc or n_dec:
            new_txt = dec_replaced
            banner_updated += 1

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

    print(
        f"Done: pixel_added={pixel_added}, gads_added={gads_added}, gads_url_fixed={gads_url_fixed}, "
        f"consent_fixed={consent_fixed}, consent_injected={consent_injected}, banner_updated={banner_updated}, "
        f"linkedin_added={linkedin_added}, webhook_tee_added={hook_added}, webhook_tee_updated={hook_updated}"
    )


if __name__ == "__main__":
    main()
