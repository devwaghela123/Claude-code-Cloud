# AVITOR card contact pages

Each visiting card's QR opens that person's page: AVITOR header, **Save contact** (one tap, straight into the phone's
contacts), **Call**, **WhatsApp**, **Email**, **Website**, the office on Google Maps, and **View all contacts**.
`card.jivoscs.com/` is the team page: every contact, **Save all**, and the website.
`site/` is a plain static site (HTML + CSS + .vcf files), no build step.

    python contact_page/build.py      # regenerate site/ from card.py (people, numbers, emails, address)

## Put it online (Vercel, free)
1. vercel.com → Add New → Project → import this GitHub repo.
2. Root Directory: `print/cards/contact_page/site`. Framework preset: Other. Deploy.
3. Project → Settings → Domains → add `card.jivoscs.com`; at the domain's DNS add the CNAME record Vercel shows
   (`card` → `cname.vercel-dns.com`).
4. Open `https://card.jivoscs.com/dev` on a phone and tap Save contact.

## Kept out of Google (and Google Alerts)
Only this site (card.jivoscs.com), not jivoscs.com:
- `robots.txt` tells every crawler, each of Google's by name, not to fetch anything.
- Every page and .vcf says `noindex, nofollow, noarchive, nosnippet` (HTTP header + meta tag).
- `vercel.json` gives any known crawler (all of Google's, Bing, AI bots, archives) a blank page with no names or
  numbers, whatever it asks for. People's phones, WhatsApp previews and the Google app get the real page.

After deploying, check: `curl -A Googlebot https://card.jivoscs.com/dev` must return the blank page.

## The QR codes
Live at `https://contacts-page-rho.vercel.app`. Each card's QR opens `https://contacts-page-rho.vercel.app/<first name>`
(`CARD_URL` in card.py). If the address changes (e.g. card.jivoscs.com), change `CARD_URL`, then rebuild everything:

    python card.py && python editable/spec.py && node editable/build_pptx.js && python contact_page/build.py
