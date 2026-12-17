# Chrome Web Store submission checklist

The code side is ready: the manifest is MV3, only the `downloads` permission is
requested, host access is limited to `juejin.cn`, there is no remote code, and
the listing text plus privacy policy are drafted here.

The remaining steps require your accounts — I cannot pay the registration fee,
accept Google's developer agreement, or grant OAuth consent for you.

## 1. Developer account (you)

1. Sign in to the [Chrome Web Store Developer Dashboard](https://chromewebstore.google.com/)
   with a dedicated Google account.
2. Pay the one-time $5 registration fee and accept the developer agreement.
3. Enable 2-Step Verification on that Google account.
4. Set the publisher name and a verified contact email.

A new publisher can normally have two published extensions.

## 2. Privacy policy URL

The draft policy lives in [`docs/privacy-policy.md`](../docs/privacy-policy.md).
To host it for free:

1. Repo Settings → Pages → Build and deployment.
2. Source: **Deploy from a branch** → `main` → `/docs` → Save.
3. Confirm `https://johntheprime.github.io/juejin-comments/privacy-policy/` loads.

Any other public URL works too; just paste it into the listing field.

## 3. Screenshots and listing fields

Follow [`LISTING.md`](LISTING.md) for the store name, summary, description,
category, icon, and screenshot guidance. Screenshots must be from a real Juejin
article with the extension visible — I cannot fabricate those honestly.

## 4. OAuth credentials for automated upload (optional)

Manual upload through the dashboard needs no credentials at all. For the
GitHub Action:

1. In Google Cloud Console, create or select a project.
2. Enable the **Chrome Web Store API** for that project.
3. Configure the OAuth consent screen (External), add scope
   `https://www.googleapis.com/auth/chromewebstore`, and add your own Google
   account as a Test user.
4. Create an **OAuth client ID** (Desktop app is simplest) and note the client
   ID and secret.
5. Use the [OAuth 2.0 Playground](https://developers.google.com/oauthplayground/)
   with that scope to obtain a refresh token.
6. Add repo secrets: `CWS_CLIENT_ID`, `CWS_CLIENT_SECRET`, `CWS_REFRESH_TOKEN`.

Heads-up: while the consent screen is in **Testing**, refresh tokens expire after
7 days. That is fine for a one-off submission; continuous automation needs a
published consent screen (and possibly Google verification for the scope).

## 5. Upload / publish

Run the **Publish to Chrome Web Store** workflow manually:

- `tag`: the GitHub Release whose ZIP should be uploaded, e.g. `v2.2`.
- `publish_target`: `none` (upload draft only), `trustedTesters`, or `default`.

The first run prints the new **item ID** — save it as the `CWS_ITEM_ID` secret so
later runs update the same item instead of creating a new one.

Start with `trustedTesters` or `none` so you can finish the listing fields in
the dashboard before a public review. The API publishes the uploaded package;
it does not fill in store listing metadata.

## 6. Review

Submitting for public distribution sends the item to Google review, typically a
few days but sometimes longer. If it is rejected, the reason arrives at the
verified contact email. The most common causes are an unnecessary permission,
an unclear single-purpose description, or a missing privacy policy — all of
which the drafted materials above address.
