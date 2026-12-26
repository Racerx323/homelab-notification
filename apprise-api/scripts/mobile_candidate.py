"""Render the isolated mobile site and a sidecar candidate without secrets."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = 'apprise-mobile.local.theama.co'


def render():
    fragment = (ROOT/'proposals/mobile-backend.caddy').read_text()
    backend = (ROOT/'templates/apprise-authenticated.Caddyfile').read_text()
    # Avoid ambiguous /notify/apprise and /status routing for marked requests.
    for route in ('notify', 'probe'):
        anchor = '\n\t@' + route + ' {'
        if backend.count(anchor) != 1:
            raise ValueError('unrecognized sidecar')
        backend = backend.replace(anchor, anchor + '\n\t\theader !X-Apprise-Mobile')
    backend = backend.replace('\n\t@notify {', '\n' + fragment + '\n\t@notify {')
    edge = ('https://' + NAME + ' {\n'
            '\tbind 10.1.0.56 fd36:5aa8:6971:1::56 {$NODE_IPV4} {$NODE_IPV6}\n\timport local_tls\n'
            + (ROOT/'proposals/mobile-edge.caddy').read_text() + '\n\trespond 403\n}\n')
    return edge, backend
