import logging

from google.oauth2 import service_account
from googleapiclient.discovery import build

import config


def get_service():
    if not config.SERVICE_ACCOUNT_FILE.exists():
        raise FileNotFoundError(
            f"service account file not found: {config.SERVICE_ACCOUNT_FILE}"
        )

    creds = service_account.Credentials.from_service_account_file(
        str(config.SERVICE_ACCOUNT_FILE),
        scopes=config.SCOPES,
    )
    return build("drive", "v3", credentials=creds, cache_discovery=False)


def start():
    service = get_service()
    logging.info("authenticated with service account: %s", config.SERVICE_ACCOUNT_FILE)
    return service
