# Authentication and data flow

## Components

The local CLI (`tools/creator.py`) reads CSV, JSON plans and local video files. It calls FFmpeg/ffprobe with argument lists, never a shell or network API. It has no login endpoint, session, password, OAuth client secret, or token database.

The optional ChatGPT/Codex workflow asks an already-authorized Metricool integration for the Instagram brand, available metric definitions, and authorized date-range analytics. The host manages authorization; the toolkit does not see or store credentials. Normalize returned organic metrics to CSV if offline calculation is needed. The CSV and derived reports belong in a private location.

CapCut is a separate optional authorized integration for editing user-provided media, captions and editable drafts where supported. Authorization is handled by the service/host connection, not this repository. A successful account lookup confirms the connection, but individual editing capabilities and permissions must still be checked.

## Request flow

1. Ask the integration for an authorized brand or account and verify the intended account.
2. Discover current analytics fields; use matching period definitions and allowed data only.
3. Retrieve the selected metrics through the host integration. Treat absent values as unknown.
4. Either analyze in the conversation or save a normalized CSV privately and run `audit`.
5. For editing, inspect local authorized clips; review cut order and timestamps; render with FFmpeg or send explicitly selected footage to the authorized CapCut workflow.
6. Verify media output and export privately. Do not publish, schedule, or engage automatically.

## Credentials and tokens

No direct Instagram Graph API client exists here. There are no passwords, bearer tokens, cookies, or refresh tokens in the code, sample data or configuration. Do not paste credentials into chat or put them in the repo. Complete provider authorization in its own approved UI. If direct API access is added later, use the official Meta OAuth flow, least-privilege scopes, encrypted secret storage, token expiry/revocation handling, and never print tokens. Do not implement private Instagram API login or automated scraping.

For GitHub, use an authorized GitHub app or normal GitHub authentication outside this toolkit. The repository itself has no auth service. Branch permissions and provider authorization are managed externally. Review public commits for secrets and personal media before pushing.
