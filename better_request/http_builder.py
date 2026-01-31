import json
from typing import Dict, Optional, Union
from urllib.parse import urlencode

class HTTPBuilder:
    @staticmethod
    def build_request(
        method: str,
        url: str,
        params: Optional[Dict[str, str]] = None,
        headers: Optional[Dict[str, str]] = None,
        body: Optional[Union[str, dict]] = None,
        version: str = "HTTP/1.1"
    ) -> bytes:

        method = method.upper()
        headers = headers or {}
        params = params or {}

        if params:
            query_string = urlencode(params)
            if "?" in url:
                url += "&" + query_string
            else:
                url += "?" + query_string

        body_str = ""
        if body is not None:
            if isinstance(body, dict):
                body_str = json.dumps(body)
                headers["Content-Type"] = headers.get("Content-Type", "application/json")
            else:
                body_str = str(body)
            headers["Content-Length"] = str(len(body_str.encode()))

        request_line = f"{method} {url} {version}\r\n"

        headers_str = ""
        for k, v in headers.items():
            headers_str += f"{k}: {v}\r\n"

        http_request = request_line + headers_str + "\r\n" + body_str
        return http_request.encode()

    @staticmethod
    def build_response(
        status_code: int,
        reason: str,
        headers: Optional[Dict[str, str]] = None,
        body: Optional[Union[str, dict]] = None,
        version: str = "HTTP/1.1"
    ) -> bytes:

        headers = headers or {}

        body_str = ""
        if body is not None:
            if isinstance(body, dict):
                body_str = json.dumps(body)
                headers["Content-Type"] = headers.get("Content-Type", "application/json")
            else:
                body_str = str(body)
            headers["Content-Length"] = str(len(body_str.encode()))

        status_line = f"{version} {status_code} {reason}\r\n"

        headers_str = ""
        for k, v in headers.items():
            headers_str += f"{k}: {v}\r\n"

        http_response = status_line + headers_str + "\r\n" + body_str
        return http_response.encode()