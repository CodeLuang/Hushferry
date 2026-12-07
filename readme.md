# Hushferry

Automatically back up a local folder to Google Drive using a **service account** with day-interval scheduling built into the Python code.

## Flow

1. Configuration is read from `.env`.
2. Authentication uses the service account credential file.
3. The script waits until the next scheduled day and time, then uploads every file in the backup folder to Google Drive.
4. The last backup time is saved to `log/last_backup.txt`, so the process repeats every `BACKUP_INTERVAL_DAYS` days.

## Setup

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Create the `.env` file from the example:

   ```bash
   cp .env.example .env
   ```

   Adjust the values:

   | Variable | Description |
   | --- | --- |
   | `SERVICE_ACCOUNT_FILE` | Path to the service account JSON file |
   | `DRIVE_FOLDER_ID` | Target Google Drive folder ID |
   | `BACKUP_DIR` | Local folder to back up |
   | `SCHEDULE_TIME` | Backup time of day, format `HH:MM` (24-hour) |
   | `BACKUP_INTERVAL_DAYS` | Run a backup every N days (default `1`) |

3. Prepare the service account:
   - Create a service account in the Google Cloud Console and enable the **Google Drive API**.
   - Download the JSON key and save it as `config/service-account.json`.
   - Copy the `client_email` from that JSON file.
   - Open the target Google Drive folder, click **Share**, then add the service account email as **Editor**.

4. Run:

   ```bash
   python src/main.py
   ```

Logs are printed to the terminal and also written to `log/process.log`.

## Notes

- The target folder ID can be taken from the Drive URL: `https://drive.google.com/drive/folders/<FOLDER_ID>`.
- A service account has its own storage, so the target folder must be shared with the service account email first.
- Files with the same name are created as new files (existing files are not overwritten).
- To force the next backup to run immediately, delete `log/last_backup.txt`.
