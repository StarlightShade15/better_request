# Better Request

### Better Request is a modern, lightweight Python HTTP/HTTPS client focused on performance, protocol control, and extensibility.

### It is designed for developers who want more control than traditional high-level libraries while keeping a simple and clean API.

## Features
-   Supports HTTP and HTTPS
-   Supports HTTP/1.0 and HTTP/1.1
-   Proxy support (HTTP / HTTPS / SOCKS)
-   Custom headers and user-agents
-   Connection reuse
-   Timeout configuration
-   Redirect handling
-   Cookie management
-   Low-level socket control
-   Minimal dependencies

## Installation

### Using pip:
```bash
pip install better-request
```
### From source:
```bash
git clone https://github.com/yourusername/better-request.git cd
better-request pip install .
```
## Quick Start

```python
from better_request import Client

client = Client( timeout=10, proxies={ “http”: “http://127.0.0.1:8080”,
“https”: “http://127.0.0.1:8080” } )

response = client.get(“https://example.com”)

print(response.status_code)
print(response.headers)
print(response.text)
```

## Advanced Usage

### Custom Headers
```python
client = Client(headers={ “User-Agent”: “BetterRequest/1.0”, “Accept”:
“/” })
```
### Using Proxies
```python
client = Client(proxies={ “http”: “http://proxy:8080”, “https”:
“socks5://proxy:1080” })
```
### Timeouts
```python
client = Client(timeout=5)
```
### POST Requests
```python
response = client.post( “https://api.example.com/data”, json={“key”:
“value”} )
```
### Supported Protocols

-  HTTP/1.0 Supported
-  HTTP/1.1 Supported
-  HTTPS Supported
-  HTTP/2 Planned

### Project Goals
-   Full protocol transparency
-   High performance networking
-   Modular architecture
-   Easy extensibility
-   Minimal overhead

### Roadmap
-   HTTP/2 and HTTP/3 support
-   Async / asyncio client
-   WebSocket support
-   Automatic proxy rotation
-   TLS fingerprint customization
-   Built-in retry system

### Contributing

Pull requests are welcome.

Please ensure:

-   Clean code
-   Consistent formatting
-   Tests for new features

License: MIT License

Author: Starlight