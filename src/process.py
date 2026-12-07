import datetime
import logging
import time

from googleapiclient.http import MediaFileUpload

import auth
import config


def upload_backup(service):
    if not config.FOLDER_ID:
        raise ValueError("DRIVE_FOLDER_ID is not set in .env")
    if not config.BACKUP_DIR.is_dir():
        raise NotADirectoryError(f"backup directory not found: {config.BACKUP_DIR}")

    files = sorted(path for path in config.BACKUP_DIR.rglob("*") if path.is_file())
    if not files:
        logging.warning("no files to back up in %s", config.BACKUP_DIR)
        return

    logging.info("starting backup of %d file(s) from %s", len(files), config.BACKUP_DIR)
    for path in files:
        metadata = {"name": path.name, "parents": [config.FOLDER_ID]}
        media = MediaFileUpload(str(path), resumable=True)
        result = (
            service.files()
            .create(body=metadata, media_body=media, fields="id,name")
            .execute()
        )
        logging.info("uploaded %s (id=%s)", result.get("name", path.name), result.get("id"))
    logging.info("backup finished")


def _parse_schedule(value):
    try:
        hour_text, minute_text = value.split(":", 1)
        hour, minute = int(hour_text), int(minute_text)
        datetime.time(hour, minute)
    except (AttributeError, ValueError):
        raise ValueError(f"invalid SCHEDULE_TIME '{value}', expected HH:MM")
    return hour, minute


def _load_last_run():
    try:
        return datetime.datetime.fromisoformat(config.LAST_BACKUP_FILE.read_text().strip())
    except (FileNotFoundError, ValueError):
        return None


def _save_last_run(when):
    config.LAST_BACKUP_FILE.parent.mkdir(parents=True, exist_ok=True)
    config.LAST_BACKUP_FILE.write_text(when.isoformat(timespec="seconds"))


def _next_run(now, hour, minute, interval_days, last_run):
    if last_run is None:
        target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if target <= now:
            target += datetime.timedelta(days=1)
        return target

    target = (last_run + datetime.timedelta(days=interval_days)).replace(
        hour=hour, minute=minute, second=0, microsecond=0
    )
    if target <= now:
        return now.replace(microsecond=0)
    return target


def _format_remaining(delta):
    total = max(0, int(delta.total_seconds()))
    hours, remainder = divmod(total, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def _wait_until(target, log_every=60):
    while True:
        remaining = (target - datetime.datetime.now()).total_seconds()
        if remaining <= 0:
            return
        logging.info(
            "next backup at %s (remaining %s)",
            target.strftime("%Y-%m-%d %H:%M:%S"),
            _format_remaining(datetime.timedelta(seconds=remaining)),
        )
        time.sleep(min(log_every, remaining))


def start():
    if not config.FOLDER_ID:
        raise ValueError("DRIVE_FOLDER_ID is not set in .env")
    if not config.BACKUP_DIR.is_dir():
        raise NotADirectoryError(f"backup directory not found: {config.BACKUP_DIR}")
    if config.BACKUP_INTERVAL_DAYS < 1:
        raise ValueError("BACKUP_INTERVAL_DAYS must be at least 1")

    hour, minute = _parse_schedule(config.SCHEDULE_TIME)
    service = auth.start()
    last_run = _load_last_run()
    logging.info(
        "backup scheduled every %d day(s) at %02d:%02d",
        config.BACKUP_INTERVAL_DAYS,
        hour,
        minute,
    )
    if last_run is not None:
        logging.info("last backup was at %s", last_run.strftime("%Y-%m-%d %H:%M:%S"))

    while True:
        next_run = _next_run(
            datetime.datetime.now(), hour, minute, config.BACKUP_INTERVAL_DAYS, last_run
        )
        logging.info("waiting for backup window at %s", next_run.strftime("%Y-%m-%d %H:%M:%S"))
        _wait_until(next_run)

        logging.info("backup window reached, starting backup now")
        try:
            upload_backup(service)
        except Exception:
            logging.exception("backup failed")
        last_run = datetime.datetime.now()
        _save_last_run(last_run)
        logging.info("next backup will be at %s",
                     _next_run(datetime.datetime.now(), hour, minute,
                               config.BACKUP_INTERVAL_DAYS, last_run).strftime("%Y-%m-%d %H:%M:%S"))
        time.sleep(1)
