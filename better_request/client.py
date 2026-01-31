import socket
import ssl
from urllib.parse import urlparse, urlencode
from typing import Optional, Dict, Union
from http_builder import HTTPBuilder
from http_parser import HTTPParser, HTTPResponse
from cookiejar import CookieJar

class Client:
    def __init__(
        self,
        headers: Optional[Dict[str, str]] = None,
        cookies_file: str = "cookies.json",
        timeout: int = 10,
        proxies: Optional[Dict[str, str]] = None,
        max_redirects: int = 5
    ):
        self.default_headers = headers or {"User-Agent": "BetterRequest/1.0", "Accept": "*/*"}
        self.timeout = timeout
        self.proxies = proxies or {}
        self.max_redirects = max_redirects
        self.cookie_jar = CookieJar(cookies_file)
        self.parser = HTTPParser()

    def _prepare_headers(self, url: str, extra_headers: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        headers = self.default_headers.copy()
        if extra_headers:
            headers.update(extra_headers)
        cookie_str = self.cookie_jar.get_cookies(url)
        if cookie_str:
            headers["Cookie"] = cookie_str
        return headers

    def _build_socket(self, hostname: str, port: int, scheme: str, proxy_url: Optional[str] = None) -> socket.socket:
        if proxy_url:
            proxy = urlparse(proxy_url)
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            sock.connect((proxy.hostname, proxy.port))

            if scheme == "https":
                connect_req = f"CONNECT {hostname}:{port} HTTP/1.1\r\nHost: {hostname}\r\n\r\n"
                sock.sendall(connect_req.encode())
                resp = sock.recv(4096).decode()
                if "200" not in resp.split(" ")[1]:
                    raise RuntimeError(f"Proxy CONNECT failed: {resp}")
                context = ssl.create_default_context()
                sock = context.wrap_socket(sock, server_hostname=hostname)
            return sock
        else:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            sock.connect((hostname, port))
            if scheme == "https":
                context = ssl.create_default_context()
                sock = context.wrap_socket(sock, server_hostname=hostname)
            return sock

    def _send_request(self, sock: socket.socket, request: bytes) -> HTTPResponse:
        sock.sendall(request)
        response_data = b""
        while True:
            try:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                response_data += chunk
            except socket.timeout:
                break
        return self.parser.parse(response_data)

    def _handle_cookies(self, url: str, response: HTTPResponse):
        cookie_header = response.headers.get("Set-Cookie")
        if cookie_header:
            self.cookie_jar.set_cookies(url, cookie_header)

    def request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, str]] = None,
        data: Optional[Union[str, dict]] = None,
        json_data: Optional[dict] = None,
        allow_redirects: bool = True
    ) -> HTTPResponse:
        redirect_count = 0
        current_url = url

        while True:
            parsed = urlparse(current_url)
            scheme, hostname, port, path = parsed.scheme, parsed.hostname, parsed.port, parsed.path or "/"
            port = port or (443 if scheme == "https" else 80)
            proxy = self.proxies.get(scheme)

            sock = self._build_socket(hostname, port, scheme, proxy)

            body = json_data if json_data is not None else data
            req_headers = self._prepare_headers(current_url, headers)
            request_bytes = HTTPBuilder.build_request(method, path, params=params, headers=req_headers, body=body)
            response = self._send_request(sock, request_bytes)
            self._handle_cookies(current_url, response)

            sock.close()

            if allow_redirects and response.headers.get("Location") and redirect_count < self.max_redirects:
                current_url = response.headers["Location"]
                redirect_count += 1
                continue
            break

        return response

    def get(self, url: str, headers: Optional[Dict[str, str]] = None, params: Optional[Dict[str, str]] = None) -> HTTPResponse:
        return self.request("GET", url, headers=headers, params=params)

    def post(self, url: str, headers: Optional[Dict[str, str]] = None, data: Optional[Union[str, dict]] = None, json_data: Optional[dict] = None) -> HTTPResponse:
        return self.request("POST", url, headers=headers, data=data, json_data=json_data)
