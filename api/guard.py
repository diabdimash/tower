# api/guard.py
"""
Keeps the local API to Tower 2's own window.

The server listens on 127.0.0.1 only, but that still lets in three kinds of caller it must refuse:

- A web page in the user's browser. It can post a form or file upload to 127.0.0.1 without a CORS
  check, so any /api request carrying an Origin other than the server's own is refused.
- A page using DNS rebinding: its own host name, pointed at 127.0.0.1. Requests are refused unless
  the Host header names this machine.
- Another program on the machine. When the server runs with a token (the installed app; not
  development), every /api request needs it. The window gets it as a SameSite=Strict cookie with the
  page, so downloads carry it too. A second start of Tower 2 reads it from window/instance.json and
  sends it as a header.
"""

import hmac
from http.cookies import SimpleCookie
from typing import Optional

from starlette.datastructures import Headers
from starlette.responses import JSONResponse

TOKEN_HEADER = 'x-tower-token'
TOKEN_COOKIE = 'tower_token'
LOCAL_HOSTS = {'127.0.0.1', 'localhost', '::1', 'testserver'}   # testserver: Starlette's TestClient


def host_name(host: str) -> str:
    """The name in a Host header, without its port: '127.0.0.1:47001' -> '127.0.0.1', '[::1]:80' -> '::1'."""
    host = host.strip().lower()
    if host.startswith('['):
        return host[1:host.find(']')] if ']' in host else host
    return host.rsplit(':', 1)[0] if host.count(':') == 1 else host


def refusal(path: str, host: str, origin: Optional[str], token: Optional[str],
            sent_header: Optional[str], sent_cookie: Optional[str], api_prefix: str = '/api') -> Optional[str]:
    """Why a request is refused, or None to let it through."""
    if host_name(host) not in LOCAL_HOSTS:
        return 'Tower only answers requests made to this machine by name (127.0.0.1 or localhost)'
    if path != api_prefix and not path.startswith(api_prefix + '/'):
        return None   # the page and its assets: nothing in them is private or changes anything
    if origin is not None and origin != f'http://{host.strip().lower()}':
        return 'Tower only answers its own window'
    if token is not None and not any(sent and hmac.compare_digest(sent, token) for sent in (sent_header, sent_cookie)):
        return 'Tower only answers its own window'
    return None


class LocalOnly:
    """ASGI middleware applying refusal() to every HTTP request."""

    def __init__(self, app, token: Optional[str] = None, api_prefix: str = '/api'):
        self.app = app
        self.token = token
        self.api_prefix = api_prefix

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            return await self.app(scope, receive, send)
        headers = Headers(scope=scope)
        why = refusal(scope['path'], headers.get('host', ''), headers.get('origin'), self.token,
                      headers.get(TOKEN_HEADER), _cookie(headers.get('cookie'), TOKEN_COOKIE), self.api_prefix)
        if why is None:
            return await self.app(scope, receive, send)
        response = JSONResponse(status_code=403, content={'error': 'Forbidden', 'detail': why})
        await response(scope, receive, send)


def _cookie(header: Optional[str], name: str) -> Optional[str]:
    if not header:
        return None
    jar = SimpleCookie()
    try:
        jar.load(header)
    except Exception:   # a malformed Cookie header is the sender's problem: treat it as no token
        return None
    return jar[name].value if name in jar else None
