SHADOWCHAT V2 — SETUP GUIDE

This starter requires a Supabase project and a static host. It supports username/nickname accounts, private 1-to-1 text messages, replies, photos/videos/files, realtime refresh, blocking and reporting. It is a starter, not a fully audited service. Do not use for sensitive or confidential communications.

1) Create a Supabase project (you may need a parent/guardian to help with account setup and hosting decisions).
2) In Supabase > SQL Editor, paste and run setup.sql.
3) In Supabase > Authentication > Providers/Email settings, disable email confirmation for this demo username-login flow. This uses a synthetic address (username@shadowchat.invalid); users cannot recover their account via email. If the setting or signup flow doesn't work, don't publish until auth is properly configured.
4) Supabase > Project Settings > API. Copy Project URL and the public anon key (NOT a secret/service-role key).
5) Open index.html in a text editor. Replace YOUR_SUPABASE_URL and YOUR_SUPABASE_ANON_KEY. Keep only the public anon key in this file. Never expose service-role/secret keys.
6) Upload the folder to a static website host. A ZIP is included for easy transfer; host instructions vary. HTTPS is required for browser security features.
7) Test using two accounts in separate browser profiles. Test blocking, report submissions, messages and attachments. Configure abuse limits and review privacy/security before sharing publicly.

Attachment size is limited to 50 MB in this starter. Supported MIME types are defined in setup.sql. Change them only after considering abuse and storage costs.

Known limitations / safety:
- No end-to-end encryption. Service admins and infrastructure may be able to access stored messages/files.
- Username-only accounts have no recovery path. A forgotten password can permanently lock out an account.
- Public profile search is limited to 100 results per query; no age verification or moderation dashboard is included.
- Report submissions are stored but no admin dashboard or review workflow is provided.
- No rate limiting, message deletion UI, content scanning, or mature abuse-prevention system yet. Do not launch broadly until these are added and tested.
- Never share passwords, addresses, school information, private photos, or other sensitive information with strangers. Block/report unwanted contact.
