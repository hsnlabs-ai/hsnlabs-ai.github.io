#!/usr/bin/env python3
"""Inject Meta Pixel, Google Tag AW-18615672138, Consent Mode v2 (EEA strict / BR opt-out), LinkedIn Insight Tag & CRM Lead Webhook Tee across all HTML routes in ~/site_hsn_labs."""

import re
from pathlib import Path

SITE_DIR = Path("/Users/hugosoares/site_hsn_labs")
PIXEL_ID = "1168556849093631"
GOOGLE_ADS_TAG_ID = "AW-18615672138"
GOOGLE_ADS_SUBACCOUNT_TAG_ID = "AW-18616395186"
GOOGLE_ADS_LOADER_MARKER = "https://www.googletagmanager.com/gtag/js?id=AW-18616395186"
GOOGLE_CONV_LEAD = "AW-18615672138/qwvOCJb_9MUdEMq60qxF"
GOOGLE_CONV_SCHEDULE = "AW-18615672138/UKJLCJD_9MUdEMq60qxF"
LINKEDIN_PARTNER_ID = "10241946"
LINKEDIN_PROMO_PARTNER_ID = "11487329"
LINKEDIN_CONV_LEAD_ID = 32751434
LINKEDIN_PROMO_CONV_LEAD_ID = 33407921
LINKEDIN_CONV_SCHEDULE_ID = 32751442
LINKEDIN_PROMO_CONV_SCHEDULE_ID = 33407929
WEBHOOK_MARKER = "macbook-air-de-hugo.tail59bc70.ts.net:10000/webhook/lead"
CONSENT_GATE_MARKER = "window.__hsnLoadMarketingPixels = function"
CONSENT_V2_MARKER = "Google Consent Mode v2 Regional"
OLD_GTM_ID = "GTM-KPL6PVKC"
OFFICIAL_GTM_ID = "GTM-KQW7W798"
OLD_GA4_ID = "G-GMK24ECXMF"
GA4_MEASUREMENT_ID = "G-5W07LG1W4K"
DUP_FBQ_LEAD_RE = re.compile(
    r"^[ \t]*if \(typeof fbq === 'function'\) fbq\('track', 'Lead', \{ content_name: '[^']+' \}\);\n",
    re.MULTILINE,
)

OLD_TEE_RE = re.compile(r"  <!-- CRM Lead Webhook Tee -->\s*<script>[\s\S]*?</script>\n?", re.S)
OLD_GOOGLE_ADS_RE = re.compile(
    r"  <!-- Google Tag \(Google Ads [^)]+\) -->\s*<script[^>]*></script>\s*<script>[\s\S]*?</script>\n?",
    re.S,
)
OLD_PIXEL_RE = re.compile(r"  <!-- Meta Pixel Code -->\s*<script>.*?</script>\n?", re.S)
OLD_UNCOMMENTED_PIXEL_RE = re.compile(
    r"\s*<script>\s*!function\(f,b,e,v,n,t,s\)[\s\S]*?1168556849093631[\s\S]*?</script>\n?",
    re.S,
)
OLD_LINKEDIN_RE = re.compile(
    r"  <!-- LinkedIn Insight Tag \(10241946\) -->\s*<script[^>]*>.*?</script>\s*<script[^>]*>.*?</script>\n?",
    re.S,
)
OLD_GATED_MARKETING_RE = re.compile(
    r"  <!-- Consent-Gated Marketing Pixels \(Meta 1168556849093631 \+ LinkedIn 10241946\) -->\s*<script>.*?</script>\n?",
    re.S,
)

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
    r"(?<=localStorage\.setItem\('hsn_cookie_consent', 'accepted'\);\n      )(.*?)(?=\n      var banner = document\.getElementById\('cookieBanner'\);)",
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
      window['ga-disable-G-5W07LG1W4K'] = false;
      window['ga-disable-AW-18615672138'] = false;
      window['ga-disable-AW-18616395186'] = false;
      if (typeof window.__hsnLoadMarketingPixels === 'function') window.__hsnLoadMarketingPixels();
      window.dataLayer = window.dataLayer || [];
      window.dataLayer.push({ 'event': 'hsn_consent_updated', 'consent_status': 'accepted' });"""

OLD_DECLINE_RE = re.compile(
    r"(?<=localStorage\.setItem\('hsn_cookie_consent', 'declined'\);\n      )(.*?)(?=\n      var banner = document\.getElementById\('cookieBanner'\);)",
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
      if (typeof window.__hsnRevokeMarketingPixels === 'function') window.__hsnRevokeMarketingPixels();
      window.dataLayer = window.dataLayer || [];
      window.dataLayer.push({ 'event': 'hsn_consent_updated', 'consent_status': 'declined' });"""

# Dynamic first/third-party analytics tags (GA4/Google Tag/LinkedIn) are served without static SRI because vendor bundles mutate on publish.
GA4_TAG_SNIPPET = """  <!-- Google Analytics 4 (G-5W07LG1W4K) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-5W07LG1W4K"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function(){window.dataLayer.push(arguments);};
    window.gtag('js', new Date());
    window.gtag('config', 'G-5W07LG1W4K');
  </script>
"""

GOOGLE_ADS_TAG_SNIPPET = """  <!-- Google Tag (Google Ads AW-18615672138 + AW-18616395186) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id=AW-18616395186"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function(){window.dataLayer.push(arguments);};
    window.gtag('js', new Date());
    window.gtag('config', 'AW-18615672138');
    window.gtag('config', 'AW-18616395186');
  </script>
"""

GATED_MARKETING_SNIPPET = """  <!-- Consent-Gated Marketing Pixels (Meta 1168556849093631 + LinkedIn 10241946) -->
  <script>
    window.__hsnIsBrazilTz = function() {
      try {
        var tz = Intl.DateTimeFormat().resolvedOptions().timeZone || '';
        return [
          'America/Sao_Paulo','America/Fortaleza','America/Recife','America/Bahia',
          'America/Belem','America/Manaus','America/Cuiaba','America/Campo_Grande',
          'America/Porto_Velho','America/Boa_Vista','America/Rio_Branco',
          'America/Maceio','America/Araguaina','America/Santarem','America/Noronha',
          'Brazil/East','Brazil/West','Brazil/Acre','Brazil/DeNoronha'
        ].indexOf(tz) !== -1;
      } catch (_) { return false; }
    };
    window.__hsnIsEeaVisitor = function() {
      return !window.__hsnIsBrazilTz();
    };
    window.__hsnMarketingAllowed = function() {
      try {
        var saved = localStorage.getItem('hsn_cookie_consent');
        if (saved === 'declined') return false;
        if (saved === 'accepted') return true;
        return window.__hsnIsBrazilTz();
      } catch (_) { return false; }
    };
    window.__hsnLoadMarketingPixels = function() {
      if (!window.__hsnMarketingAllowed() || window.__hsnMarketingLoaded) return;
      window.__hsnMarketingLoaded = true;
      !function(f,b,e,v,n,t,s)
      {if(f.fbq)return;n=f.fbq=function(){n.callMethod?
      n.callMethod.apply(n,arguments):n.queue.push(arguments)};
      if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';
      n.queue=[];t=b.createElement(e);t.async=!0;
      t.src=v;s=b.getElementsByTagName(e)[0];
      s.parentNode.insertBefore(t,s)}(window, document,'script',
      'https://connect.facebook.net/en_US/fbevents.js');
      window.fbq('init', '1168556849093631');
      window.fbq('track', 'PageView');
      window._linkedin_partner_id = "10241946";
      window._linkedin_data_partner_ids = window._linkedin_data_partner_ids || [];
      if (window._linkedin_data_partner_ids.indexOf("10241946") === -1) {
        window._linkedin_data_partner_ids.push("10241946");
      }
      if (window._linkedin_data_partner_ids.indexOf("11487329") === -1) {
        window._linkedin_data_partner_ids.push("11487329");
      }
      (function(l) {
        if (!l){window.lintrk = function(a,b){window.lintrk.q.push([a,b]);};window.lintrk.q=[];}
        var s = document.getElementsByTagName("script")[0];
        var b = document.createElement("script");
        b.type = "text/javascript";b.async = true;
        b.src = "https://snap.licdn.com/li.lms-analytics/insight.min.js";
        s.parentNode.insertBefore(b, s);
      })(window.lintrk);
    };
    window.__hsnRevokeMarketingPixels = function() {
      window['ga-disable-G-5W07LG1W4K'] = true;
      window['ga-disable-AW-18615672138'] = true;
      window['ga-disable-AW-18616395186'] = true;
      try { if (typeof window.fbq === 'function') window.fbq('consent', 'revoke'); } catch (_) {}
      window.fbq = function() {};
      window.lintrk = function() {};
      try {
        ['_fbp', '_fbc', '_gcl_au', 'li_sugr', 'bcookie', 'lidc'].forEach(function(c) {
          document.cookie = c + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/; domain=.' + location.hostname;
          document.cookie = c + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/';
        });
      } catch (_) {}
    };
    (function() {
      try {
        if (localStorage.getItem('hsn_cookie_consent') === 'declined') {
          window.__hsnRevokeMarketingPixels();
        }
      } catch (_) {}
      window.__hsnLoadMarketingPixels();
    })();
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
      window.__hsnTrackSchedule = function(meta) {
        if (typeof window.__hsnMarketingAllowed === 'function' && !window.__hsnMarketingAllowed()) return;
        var sid = 'hsn_sch_' + Date.now() + '_' + Math.random().toString(36).slice(2, 8);
        try {
          if (typeof window.gtag === 'function') {
            window.gtag('event', 'conversion', { 'send_to': 'AW-18615672138/UKJLCJD_9MUdEMq60qxF', 'value': 1.0, 'currency': 'BRL', 'transaction_id': sid });
          }
          if (typeof window.fbq === 'function') {
            window.fbq('track', 'Schedule', meta || {}, { eventID: sid });
          }
          if (typeof window.lintrk === 'function') {
            window.lintrk('track', { conversion_id: 32751442 });
            window.lintrk('track', { conversion_id: 33407929 });
          }
        } catch (_) {}
      };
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
            var eventId = payload.event_id || ('hsn_' + Date.now() + '_' + Math.random().toString(36).slice(2, 8));
            payload.event_id = eventId;
            var consentVal = null;
            try { consentVal = localStorage.getItem('hsn_cookie_consent'); } catch (_) {}
            payload.cookie_consent = consentVal || (typeof window.__hsnIsEeaVisitor === 'function' && window.__hsnIsEeaVisitor() ? 'eea_pending' : 'implicit_br');
            origFetch('https://macbook-air-de-hugo.tail59bc70.ts.net:10000/webhook/lead', {
              method: 'POST',
              mode: 'cors',
              keepalive: true,
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify(payload)
            }).catch(function() {});
            var ftype = String(payload.type || '').toLowerCase();
            var allowed = typeof window.__hsnMarketingAllowed !== 'function' || window.__hsnMarketingAllowed();
            if (allowed && ftype !== 'newsletter') {
              if (typeof window.gtag === 'function') {
                if (payload.email) {
                  window.gtag('set', 'user_data', { 'email': String(payload.email).trim().toLowerCase() });
                }
                window.gtag('event', 'conversion', { 'send_to': 'AW-18615672138/qwvOCJb_9MUdEMq60qxF', 'value': 1.0, 'currency': 'BRL', 'transaction_id': eventId });
              }
              if (typeof window.fbq === 'function') {
                window.fbq('track', 'Lead', { content_name: ftype || 'assessment' }, { eventID: eventId });
              }
              if (typeof window.lintrk === 'function') {
                window.lintrk('track', { conversion_id: 32751434 });
                window.lintrk('track', { conversion_id: 33407921 });
              }
            }
          }
        } catch (_) {}
        return origFetch(input, init);
      };
    })();
  </script>
"""


def main() -> None:
    marketing_updated = 0
    gads_added = 0
    gads_url_fixed = 0
    consent_fixed = 0
    consent_injected = 0
    banner_updated = 0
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

        if OLD_GTM_ID in new_txt:
            new_txt = new_txt.replace(OLD_GTM_ID, OFFICIAL_GTM_ID)
        if OLD_GA4_ID in new_txt:
            new_txt = new_txt.replace(OLD_GA4_ID, GA4_MEASUREMENT_ID)

        new_txt = DUP_FBQ_LEAD_RE.sub("", new_txt)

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
            if new_txt != txt:
                banner_updated += 1

        if GOOGLE_ADS_LOADER_MARKER not in new_txt or "window.gtag('config', 'AW-18615672138')" not in new_txt:
            new_txt = OLD_GOOGLE_ADS_RE.sub("", new_txt)
            new_txt = new_txt.replace("</head>", GOOGLE_ADS_TAG_SNIPPET + "</head>", 1)
            gads_added += 1

        is_redirect = 'http-equiv="refresh"' in new_txt.lower() or "http-equiv='refresh'" in new_txt.lower()
        is_scratch = (
            rel.startswith("assets/")
            or rel.startswith("agentic_pilot_canvas_v0.")
            or rel.startswith("langchain-")
            or rel in ("carreira_em_y_high_ic.html", "high_ic_domino_cover.html", "chat_preview_architecture.html")
        )
        if not is_redirect and not is_scratch and f"gtag('config', '{GA4_MEASUREMENT_ID}')" not in new_txt:
            new_txt = new_txt.replace("</head>", GA4_TAG_SNIPPET + "</head>", 1)

        # Migrate unconditional Meta + LinkedIn blocks into unified EEA/Reject-gated loader
        stripped = OLD_PIXEL_RE.sub("", new_txt)
        stripped = OLD_UNCOMMENTED_PIXEL_RE.sub("", stripped)
        stripped = OLD_LINKEDIN_RE.sub("", stripped)
        if stripped != new_txt or CONSENT_GATE_MARKER not in stripped or "ga-disable-AW-18616395186" not in stripped or LINKEDIN_PROMO_PARTNER_ID not in stripped:
            stripped = OLD_GATED_MARKETING_RE.sub("", stripped)
            new_txt = stripped.replace("</head>", GATED_MARKETING_SNIPPET + "</head>", 1)
            marketing_updated += 1

        if WEBHOOK_MARKER not in new_txt:
            new_txt = new_txt.replace("</head>", WEBHOOK_TEE_SNIPPET + "</head>", 1)
            hook_added += 1
        elif (GOOGLE_CONV_LEAD not in new_txt or str(LINKEDIN_CONV_LEAD_ID) not in new_txt or str(LINKEDIN_PROMO_CONV_LEAD_ID) not in new_txt) and OLD_TEE_RE.search(new_txt):
            new_txt = OLD_TEE_RE.sub(lambda _m: WEBHOOK_TEE_SNIPPET, new_txt, count=1)
            hook_updated += 1

        if new_txt != txt:
            html_path.write_text(new_txt, encoding="utf-8")

    print(
        f"Done: marketing_updated={marketing_updated}, gads_added={gads_added}, gads_url_fixed={gads_url_fixed}, "
        f"consent_fixed={consent_fixed}, consent_injected={consent_injected}, banner_updated={banner_updated}, "
        f"webhook_tee_added={hook_added}, webhook_tee_updated={hook_updated}"
    )


if __name__ == "__main__":
    main()
