"""Upload a local file as a Confluence page attachment using API-token auth."""

import argparse
import base64
import http.client
import json
import os
import re
import ssl
import sys
import uuid
from pathlib import Path
from urllib.parse import urlsplit


def upload_attachment(base_url: str, content_id: str, file_path: Path) -> bytes:
    email = os.environ.get("CONFLUENCE_EMAIL")
    api_token = os.environ.get("CONFLUENCE_API_TOKEN")
    if not email or not api_token:
        raise ValueError(
            "Set CONFLUENCE_EMAIL and CONFLUENCE_API_TOKEN in the process environment."
        )
    if not re.fullmatch(r"[0-9]+", content_id):
        raise ValueError("The Confluence content ID must contain digits only.")
    if not file_path.is_file():
        raise ValueError(f"Attachment file does not exist: {file_path}")

    parsed_url = urlsplit(base_url)
    if (
        parsed_url.scheme != "https"
        or not parsed_url.hostname
        or not parsed_url.hostname.lower().endswith(".atlassian.net")
        or parsed_url.port not in (None, 443)
        or parsed_url.username
        or parsed_url.password
        or parsed_url.query
        or parsed_url.fragment
    ):
        raise ValueError("Provide an HTTPS Atlassian Cloud site URL without credentials or query.")

    prefix_path = parsed_url.path.rstrip("/")
    if prefix_path.endswith("/wiki"):
        api_path = f"{prefix_path}/rest/api/content/{content_id}/child/attachment"
    elif not prefix_path:
        api_path = f"/wiki/rest/api/content/{content_id}/child/attachment"
    else:
        raise ValueError("The base URL path must be empty or end with /wiki.")

    boundary = f"----CopilotUpload{uuid.uuid4().hex}"
    filename = file_path.name
    if "\r" in filename or "\n" in filename or '"' in filename:
        raise ValueError("The attachment filename contains unsupported characters.")
    prefix = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        "Content-Type: text/html\r\n\r\n"
    ).encode("utf-8")
    suffix = f"\r\n--{boundary}--\r\n".encode("ascii")
    file_size = file_path.stat().st_size
    if file_size == 0:
        raise ValueError("The attachment file is empty.")
    auth_value = base64.b64encode(f"{email}:{api_token}".encode("utf-8")).decode("ascii")

    connection = http.client.HTTPSConnection(
        parsed_url.hostname,
        parsed_url.port,
        timeout=120,
        context=ssl.create_default_context(),
    )
    try:
        connection.putrequest("POST", api_path)
        connection.putheader("Accept", "application/json")
        connection.putheader("X-Atlassian-Token", "nocheck")
        connection.putheader("Authorization", f"Basic {auth_value}")
        connection.putheader("Content-Type", f"multipart/form-data; boundary={boundary}")
        connection.putheader("Content-Length", str(len(prefix) + file_size + len(suffix)))
        connection.endheaders()
        connection.send(prefix)
        with file_path.open("rb") as attachment:
            while chunk := attachment.read(64 * 1024):
                connection.send(chunk)
        connection.send(suffix)
        response = connection.getresponse()
        response_body = response.read()
        if response.status < 200 or response.status >= 300:
            raise RuntimeError(
                f"Confluence upload failed (HTTP {response.status} {response.reason})."
            )
        return response_body
    finally:
        connection.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", required=True, help="Confluence site URL, e.g. https://example.atlassian.net")
    parser.add_argument("--content-id", required=True, help="Numeric ID of the target Confluence page")
    parser.add_argument("--file", required=True, type=Path, help="Local attachment file")
    args = parser.parse_args()

    try:
        response_body = upload_attachment(args.base_url, args.content_id, args.file)
    except (OSError, http.client.HTTPException, ValueError, RuntimeError) as error:
        print(str(error), file=sys.stderr)
        return 1

    try:
        response = json.loads(response_body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        print("Confluence accepted the upload but returned an unreadable response.", file=sys.stderr)
        return 1
    print(json.dumps(response, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
