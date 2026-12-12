from __future__ import annotations

import argparse
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow


SCOPE = ["https://www.googleapis.com/auth/youtube.upload"]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Authorize Reels Publisher with YouTube without printing tokens."
    )
    parser.add_argument("client_secrets", type=Path)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("secrets/youtube-token.json"),
    )
    args = parser.parse_args()
    flow = InstalledAppFlow.from_client_secrets_file(str(args.client_secrets), SCOPE)
    credentials = flow.run_local_server(
        host="127.0.0.1",
        port=0,
        authorization_prompt_message="Откройте эту ссылку для подключения YouTube:\n{url}",
        success_message="YouTube подключён. Можно закрыть вкладку.",
        open_browser=True,
        access_type="offline",
        prompt="consent",
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(credentials.to_json(), encoding="utf-8")
    args.output.chmod(0o600)
    print(f"YouTube credentials saved to {args.output.resolve()}")


if __name__ == "__main__":
    main()
