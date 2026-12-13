# Yandex Music search proxy for Netlify

This small Netlify Function forwards track-search requests to Yandex Music.
It does not download, store, or proxy audio.

## Deploy

1. Upload this folder to a GitHub repository (or deploy it using Netlify's manual deploy workflow if supported for Functions).
2. In Netlify, choose **Add new site → Import an existing project** and connect the repository.
3. Build settings:
   - Build command: leave empty
   - Publish directory: `public`
4. Deploy the site.

After deployment, test this URL in a browser:

`https://YOUR-SITE.netlify.app/.netlify/functions/yandex-search?text=GUF%20Ice%20Baby`

A successful response is JSON from Yandex. A JSON error with `upstreamStatus` means Netlify reached Yandex but Yandex rejected/failed the request.

## Extension change

Once the function is deployed, set the proxy base URL in `uncensor-alts.js` to:

`https://YOUR-SITE.netlify.app/.netlify/functions/yandex-search?text=`

Then change the Yandex search URL construction so it calls the function with the encoded query, rather than calling `api.music.yandex.net` directly. Do not append the old Yandex `type/page/nocorrect` parameters; the function adds them.

This endpoint is intentionally a simple public search proxy. It has no authentication or rate limiting. Do not use it as a general-purpose URL proxy.
