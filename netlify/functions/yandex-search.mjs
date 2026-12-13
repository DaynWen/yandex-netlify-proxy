// Netlify Function: server-side proxy for Yandex Music track search.
// This does NOT store audio or Yandex credentials. It only forwards search queries.

const YANDEX_SEARCH_URL = "https://api.music.yandex.net/search";

export default async (request) => {
  const corsHeaders = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Allow-Methods": "GET, OPTIONS",
    "Cache-Control": "no-store",
  };

  if (request.method === "OPTIONS") {
    return new Response(null, { status: 204, headers: corsHeaders });
  }

  if (request.method !== "GET") {
    return Response.json(
      { error: "Method not allowed" },
      { status: 405, headers: corsHeaders }
    );
  }

  const incomingUrl = new URL(request.url);
  const query = (incomingUrl.searchParams.get("text") || "").trim();

  if (!query || query.length > 200) {
    return Response.json(
      { error: "Provide a search query (1–200 characters)." },
      { status: 400, headers: corsHeaders }
    );
  }

  const yandexUrl = new URL(YANDEX_SEARCH_URL);
  yandexUrl.searchParams.set("text", query);
  yandexUrl.searchParams.set("type", "track");
  yandexUrl.searchParams.set("page", "0");
  yandexUrl.searchParams.set("nocorrect", "true");

  try {
    const upstream = await fetch(yandexUrl, {
      method: "GET",
      headers: {
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (compatible; UncensorAlts/1.0)",
      },
      signal: AbortSignal.timeout(12000),
    });

    const body = await upstream.text();

    if (!upstream.ok) {
      return Response.json(
        {
          error: "Yandex Music returned an error.",
          upstreamStatus: upstream.status,
          details: body.slice(0, 500),
        },
        { status: 502, headers: corsHeaders }
      );
    }

    // Validate JSON before returning it to the extension.
    let parsed;
    try {
      parsed = JSON.parse(body);
    } catch {
      return Response.json(
        { error: "Yandex Music returned invalid JSON." },
        { status: 502, headers: corsHeaders }
      );
    }

    return Response.json(parsed, {
      status: 200,
      headers: { ...corsHeaders, "Cache-Control": "public, max-age=30" },
    });
  } catch (error) {
    return Response.json(
      {
        error: "Could not reach Yandex Music from Netlify.",
        details: error?.name === "TimeoutError" ? "Upstream timeout" : String(error),
      },
      { status: 502, headers: corsHeaders }
    );
  }
};
