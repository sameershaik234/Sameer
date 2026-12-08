#!/usr/bin/env python3
"""ONE-TIME owner setup, run on your own computer: get a YouTube refresh token.

  python3 get_youtube_token.py CLIENT_ID CLIENT_SECRET

Opens Google sign-in in your browser; choose the channel's Google account and allow access.
Prints YT_REFRESH_TOKEN to paste into the GitHub repository secrets. Stdlib only.
"""
import http.server, json, sys, urllib.parse, urllib.request, webbrowser

cid, secret = sys.argv[1], sys.argv[2]
PORT = 8765
redirect = "http://127.0.0.1:%d/" % PORT
scopes = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly https://www.googleapis.com/auth/yt-analytics.readonly"
url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
    "client_id": cid, "redirect_uri": redirect, "response_type": "code", "scope": scopes,
    "access_type": "offline", "prompt": "consent"})
code = {}


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        code["v"] = q.get("code", [""])[0]
        self.send_response(200); self.end_headers()
        self.wfile.write(b"Done. You can close this tab and go back to the terminal.")

    def log_message(self, *a):
        pass


print("Opening browser... if it does not open, visit:\n" + url)
webbrowser.open(url)
http.server.HTTPServer(("127.0.0.1", PORT), H).handle_request()
data = urllib.parse.urlencode({"code": code["v"], "client_id": cid, "client_secret": secret,
                               "redirect_uri": redirect, "grant_type": "authorization_code"}).encode()
tok = json.loads(urllib.request.urlopen("https://oauth2.googleapis.com/token", data=data).read())
print("\nYT_REFRESH_TOKEN =", tok.get("refresh_token") or tok)
