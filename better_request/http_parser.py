import json
from urllib.parse import urlparse, parse_qs
from typing import Dict, Optional, Union

class HTTPResponse:
    def __init__(self, url: str, method: str, path: str, params: Dict[str, str], headers: Dict[str, str], body: Optional[Union[str, dict]], version: str):
        self.url = url
        self.method = method
        self.path = path
        self.params = params
        self.headers = headers
        self.body = body
        self.version = version

    def __repr__(self):
        return f"<HTTPResponse method={self.method} path={self.path} params={self.params} version={self.version} headers={self.headers} body={self.body}>"

class HTTPParser:
    def __init__(self):
        pass

    def parse(self, payload: bytes) -> HTTPResponse:
        data = payload.decode(errors='ignore')
        lines = data.split("\r\n")

        request_line = lines[0].split()
        if len(request_line) != 3:
            raise ValueError("Invalid HTTP request line")
        method, full_path, version = request_line
        version = version.upper()
        if version not in ("HTTP/1.0", "HTTP/1.1"):
            raise ValueError(f"Unsupported HTTP version: {version}")

        parsed_url = urlparse(full_path)
        path = parsed_url.path
        params = {k: v[0] for k, v in parse_qs(parsed_url.query).items()}

        headers = {}
        i = 1
        while i < len(lines) and lines[i]:
            if ": " in lines[i]:
                key, value = lines[i].split(": ", 1)
                headers[key.strip()] = value.strip()
            i += 1

        body_lines = lines[i+1:] if i+1 < len(lines) else []
        body_str = "\r\n".join(body_lines).strip()
        body = None

        if body_str:
            if headers.get("Transfer-Encoding", "").lower() == "chunked":
                body = self._parse_chunked(body_str)
            else:
                content_type = headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        body = json.loads(body_str)
                    except json.JSONDecodeError:
                        body = body_str
                else:
                    body = body_str

        return HTTPResponse(url=full_path, method=method, path=path, params=params, headers=headers, body=body, version=version)

    def _parse_chunked(self, body_str: str) -> str:
        result = ""
        while body_str:
            idx = body_str.find("\r\n")
            if idx == -1:
                break
            chunk_size_hex = body_str[:idx]
            try:
                chunk_size = int(chunk_size_hex, 16)
            except ValueError:
                break
            body_str = body_str[idx+2:]
            if chunk_size == 0:
                break
            result += body_str[:chunk_size]
            body_str = body_str[chunk_size+2:]
        return result
