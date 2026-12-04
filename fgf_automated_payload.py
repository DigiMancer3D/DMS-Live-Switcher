"""Shared FGF automated cue data contract. No file paths or arbitrary card fields."""
from urllib.parse import urlsplit, parse_qsl
import ipaddress

LIMITS = {'claim': 500, 'evidence': 4000, 'openQuestion': 5000, 'sourceLink': 2000}

def validate_fields(fields):
    if not isinstance(fields, dict) or set(fields) != set(LIMITS):
        raise ValueError('Automated Cue must contain exactly the three information fields and QR link')
    for key, limit in LIMITS.items():
        val = fields[key]
        if not isinstance(val, str) or len(val) > limit or any(ord(c)<32 and c not in '\n\t\r' for c in val):
            raise ValueError('Invalid Automated Cue field: '+key)
    link = fields['sourceLink']
    if link:
        parsed = urlsplit(link)
        host = parsed.hostname or ''
        if parsed.scheme not in ('http','https') or not host or parsed.username or parsed.password or any(c.isspace() for c in link):
            raise ValueError('QR link must be a public HTTP(S) address')
        if host.lower().rstrip('.') == 'localhost' or host.lower().endswith('.local'):
            raise ValueError('Local QR links are not allowed')
        try: ip = ipaddress.ip_address(host)
        except ValueError: ip = None
        if ip is not None and not ip.is_global:
            raise ValueError('Local/private IP QR links are not allowed')
        if any(k.lower().replace('-','_') in {'token','access_token','api_key','apikey','password','secret','auth','signature','pin','code'} for k,v in parse_qsl(parsed.query)):
            raise ValueError('QR link contains a potential credential')
    return dict(fields)
