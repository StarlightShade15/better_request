import json
import os
from urllib.parse import urlparse
from typing import Dict, Optional, List

class Cookie:
    def __init__(self, name: str, value: str, domain: str = "", path: str = "/", secure: bool = False):
        self.name = name
        self.value = value
        self.domain = domain
        self.path = path
        self.secure = secure

    def __repr__(self):
        return f"<Cookie {self.name}={self.value}; domain={self.domain}; path={self.path}; secure={self.secure}>"

class CookieJar:
    def __init__(self, filepath: str = "cookies.json"):
        self.cookies: Dict[str, List[Cookie]] = {}
        self.filepath = filepath
        self._load()

    def _load(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r") as f:
                    data = json.load(f)
                    for domain, cookie_list in data.items():
                        self.cookies[domain] = [Cookie(**c) for c in cookie_list]
            except Exception:
                self.cookies = {}

    def save(self):
        data = {}
        for domain, cookie_list in self.cookies.items():
            data[domain] = [c.__dict__ for c in cookie_list]
        with open(self.filepath, "w") as f:
            json.dump(data, f, indent=2)

    def set_cookies(self, url: str, set_cookie_header: str):
        parsed = urlparse(url)
        domain = parsed.hostname
        path = parsed.path or "/"

        if not set_cookie_header:
            return

        if domain not in self.cookies:
            self.cookies[domain] = []

        for part in set_cookie_header.split(","):
            for cookie_str in part.split(";"):
                if "=" in cookie_str:
                    k, v = cookie_str.strip().split("=", 1)
                    self.cookies[domain].append(Cookie(name=k, value=v, domain=domain, path=path))
        self.save()

    def get_cookies(self, url: str) -> str:
        parsed = urlparse(url)
        domain = parsed.hostname
        path = parsed.path or "/"
        cookie_str = ""
        if domain in self.cookies:
            valid = [c for c in self.cookies[domain] if path.startswith(c.path)]
            cookie_str = "; ".join(f"{c.name}={c.value}" for c in valid)
        return cookie_str

    def clear(self):
        self.cookies = {}
        if os.path.exists(self.filepath):
            os.remove(self.filepath)
