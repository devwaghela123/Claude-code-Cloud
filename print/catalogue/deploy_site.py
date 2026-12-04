"""Deploy print/catalogue/site to Vercel as project kunwar-avitor → https://kunwar-avitor.vercel.app (the QR on the prints).
The token is never stored in the repo: VERCEL_TOKEN=... python3 print/catalogue/deploy_site.py
Needs a token that can create/deploy projects in the team (Dev, 4 Dec: a vcp_ token works; vck_ tokens were refused)."""
import base64, json, os, sys, urllib.request, urllib.error
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site')
TEAM, NAME, TOKEN = 'team_VzYrgKxeA5FT8HXLsYIIa9tJ', 'kunwar-avitor', os.environ.get('VERCEL_TOKEN')
if not TOKEN: sys.exit('set VERCEL_TOKEN')
files = [{'file': os.path.relpath(os.path.join(r, f), SITE), 'encoding': 'base64',
          'data': base64.b64encode(open(os.path.join(r, f), 'rb').read()).decode()} for r, _, fs in os.walk(SITE) for f in fs]
body = {'name': NAME, 'files': files, 'target': 'production', 'projectSettings': {'framework': None, 'buildCommand': None, 'outputDirectory': None}}
req = urllib.request.Request(f'https://api.vercel.com/v13/deployments?teamId={TEAM}&skipAutoDetectionConfirmation=1', json.dumps(body).encode(),
                             {'Authorization': f'Bearer {TOKEN}', 'Content-Type': 'application/json'})
try:
    d = json.load(urllib.request.urlopen(req))
except urllib.error.HTTPError as e:
    sys.exit(f'HTTP {e.code} {e.read().decode()[:400]}')
print(d.get('readyState'), 'https://' + NAME + '.vercel.app', d.get('url'))
