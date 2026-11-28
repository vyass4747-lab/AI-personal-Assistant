import ipaddress
import socket

import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse

from langchain_core.tools import tool


MAX_PAGE_SIZE = 2 * 1024 * 1024  # 2 MB
MAX_TEXT_LENGTH = 12000


def validate_url(url: str) -> str:
    """Validate URL before making an HTTP request."""

    parsed_url = urlparse(url)

    if parsed_url.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are allowed.")

    if not parsed_url.hostname:
        raise ValueError("Invalid URL.")

    hostname = parsed_url.hostname.lower()

    if hostname == "localhost" or hostname.endswith(".localhost"):
        raise ValueError("Local URLs are not allowed.")

    try:
        ip_addresses = socket.getaddrinfo(
            hostname,
            None,
            type=socket.SOCK_STREAM
        )

        for address in ip_addresses:
            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                raise ValueError("Private or local IP addresses are not allowed.")

    except socket.gaierror:
        raise ValueError("Unable to resolve the website hostname.")

    return url


@tool
def web_page_reader(url: str) -> str:
    """Fetch a public webpage and extract its readable text content."""

    url = url.strip()

    if not url:
        raise ValueError("URL cannot be empty.")

    url = validate_url(url)

    try:
        response = requests.get(
            url,
            timeout=(5, 15),
            headers={
                "User-Agent": "ALma-ResearchBot/1.0"
            },
            allow_redirects=False,
            stream=True
        )

        with response:
            if 300 <= response.status_code < 400:
                raise ValueError("Redirects are not supported.")

            response.raise_for_status()

            content_type = response.headers.get("Content-Type", "")

            if "text/html" not in content_type.lower():
                raise ValueError("The URL does not point to an HTML webpage.")

            content_length = response.headers.get("Content-Length")

            if content_length and int(content_length) > MAX_PAGE_SIZE:
                raise ValueError("Webpage is too large to process.")

            html_chunks = []
            total_size = 0

            for chunk in response.iter_content(chunk_size=8192):
                total_size += len(chunk)

                if total_size > MAX_PAGE_SIZE:
                    raise ValueError("Webpage exceeded the maximum allowed size.")

                html_chunks.append(chunk)

            html_content = b"".join(html_chunks)

        soup = BeautifulSoup(html_content, "html.parser")

        # Remove unnecessary HTML elements
        for element in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "noscript",
            "iframe"
        ]):
            element.decompose()

        title = soup.title.get_text(strip=True) if soup.title else "Untitled"

        page_text = soup.get_text(
            separator=" ",
            strip=True
        )

        if not page_text:
            return "No readable text found on this webpage."

        page_text = page_text[:MAX_TEXT_LENGTH]

        return f"""
Title: {title}
URL: {url}

Content:
{page_text}
"""

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to fetch webpage: {error}"
        ) from error


if __name__ == "__main__":
    page_url = input("Enter webpage URL: ").strip()

    try:
        result = web_page_reader.invoke({"url": page_url})
        print("\n", result)

    except Exception as error:
        print(f"\nError: {error}")
