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

`vercel.json` (written by build.py) serves each `.vcf` as a contact card and keeps the pages out of search results.

## The QR codes
The cards' QRs point at `https://card.jivoscs.com/<first name>` (`CARD_URL` in card.py). They are a mock until that
address is live. If the pages end up somewhere else, change `CARD_URL`, then rebuild everything:

    python card.py && python editable/spec.py && node editable/build_pptx.js && python contact_page/build.py
