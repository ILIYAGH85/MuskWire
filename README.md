# Muskwire

Muskwire is an Android news intelligence app for Elon Musk and his corporate ecosystem: Tesla, SpaceX, xAI, X, Neuralink, The Boring Company, and related projects.

## Project source

The complete MVP source is stored in `.muskwire/source-parts/` as a Base64-split ZIP archive. GitHub Actions reconstructs it before running tests and building the Android debug APK.

## Build

Open **Actions** and select **Muskwire Android build**, or push a commit to `main`. The workflow runs the backend tests and creates a downloadable `muskwire-debug-apk` artifact.

## Current scope

The MVP includes an Android Jetpack Compose client, a Python RSS/Atom collection backend, a source registry, multi-company tagging, story clustering, and API endpoints. It is not exhaustive internet monitoring. See the bundled `README.md` and `STATUS.md` for setup instructions and known limits.

## Security

Do not commit API keys. Keep the backend behind an authenticated HTTPS endpoint before exposing it outside a trusted network.
