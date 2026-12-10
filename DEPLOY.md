# Deploy the Muskwire backend

The Android app uses this backend URL:

`https://muskwire-iliya-api-85.onrender.com/`

## Deploy

1. Sign in to Render.
2. Select **New → Blueprint**.
3. Connect the GitHub account that owns `ILIYAGH85/MuskWire`.
4. Select this repository and deploy the blueprint in `render.yaml`.
5. Wait for the service to become **Live**.
6. Open `https://muskwire-iliya-api-85.onrender.com/api/health`. A JSON response with `"ok": true` confirms that the API is online.

The repository's Android workflow builds the APK with this API URL and adds the Muskwire launcher and in-app icon.

## Free-tier limits

The blueprint uses a free Render web service. It can sleep after inactivity, so the first request can take time to wake it. Its local SQLite database is not persistent across service replacement or restart. The app requests a sync when it starts, so it can repopulate the feed, but saved server-side history is not guaranteed. A persistent disk requires a paid service.

If Render assigns a different hostname, update the URL in `.github/workflows/android-build.yml` and rebuild the APK.
