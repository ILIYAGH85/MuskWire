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

The Render build extracts the backend and applies `ops/patch_backend.py`. This replaces the old Google News search feeds with direct publisher RSS feeds. The first source set includes Bloomberg, CNBC, Financial Times, The Wall Street Journal, The Verge, TechCrunch, Ars Technica, WIRED, Engadget, SpaceNews, Payload, Spaceflight Now, NASA, Electrek, InsideEVs, TESLARATI, and IEEE Spectrum.

The collector keeps the publisher name and original article URL. It filters out stories that do not match Elon Musk or a supported company. It reads RSS metadata and summaries; it does not bypass article paywalls or copy full paid articles.

Google News is not used as a publisher source. Reuters does not currently offer a public RSS feed that this collector can use. A licensed Reuters API or approved provider would be needed to add it as a direct source.

## Android build

The Android workflow applies the same backend patch, runs the backend and source-registry tests, then builds the APK. The app uses the Render URL above.

## Free-tier limits

The blueprint uses a free Render web service. It can sleep after inactivity, so the first request can take time to wake it. Its local SQLite database is not persistent across service replacement or restart. The app requests a sync when it starts, so it can repopulate the feed, but saved server-side history is not guaranteed. A persistent disk requires a paid service.

If Render assigns a different hostname, update the URL in `.github/workflows/android-build.yml` and rebuild the APK.
