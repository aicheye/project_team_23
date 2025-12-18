Python/Flask backend for CampusYap

See the API documentation in `/CampusYap/docs/api.md` for details on endpoints and the new authorization flow.

Authentication note:
- After verifying a device via `POST /api/verify` and confirming the token, include the device identifier in requests using the header:

  `Authorization: Bearer <device_id>`

This README is intentionally short; full details are in the main project directory (`/CampusYap/...`)
