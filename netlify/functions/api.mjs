export default async (request, context) => {
  const backend = (process.env.LINGO_API_URL || "").replace(/\/$/, "");
  if (!backend) {
    return new Response(JSON.stringify({ detail: "LINGO_API_URL is not configured." }), {
      status: 500,
      headers: { "content-type": "application/json" },
    });
  }

  const incomingUrl = new URL(request.url);
  const marker = "/.netlify/functions/api/";
  const suffix = incomingUrl.pathname.includes(marker)
    ? incomingUrl.pathname.slice(incomingUrl.pathname.indexOf(marker) + marker.length)
    : incomingUrl.pathname.replace(/^\/api\/?/, "");
  const apiPath = `/api/${suffix}`.replace(/\/+/g, "/");

  // Handle translation in the Netlify function to avoid Render IP quota issues
  if (apiPath === "/api/translate/" && request.method === "POST") {
    try {
      const body = await request.json();
      const { text, source, target: targetLang } = body;
      if (!text || source === targetLang) {
        return new Response(JSON.stringify({ translation: text || "" }), {
          status: 200,
          headers: { "content-type": "application/json" },
        });
      }
      const myMemoryUrl = `https://api.mymemory.translated.net/get?q=${encodeURIComponent(text)}&langpair=${encodeURIComponent(source)}|${encodeURIComponent(targetLang)}`;
      const translationRes = await fetch(myMemoryUrl, { signal: AbortSignal.timeout(10000) });
      const payload = await translationRes.json();
      if (payload.responseStatus === 200) {
        const result = payload.responseData?.translatedText?.trim();
        if (result && result.toUpperCase() !== "PLEASE SELECT TWO DISTINCT LANGUAGES") {
          // Save to history on backend if user is authenticated, passing pre-translated result
          const authHeader = request.headers.get("Authorization");
          if (authHeader) {
            const backendUrl = `${backend}/api/translate/`;
            fetch(backendUrl, {
              method: "POST",
              headers: { "Content-Type": "application/json", "Authorization": authHeader },
              body: JSON.stringify({ text, source, target: targetLang, translation: result }),
              signal: AbortSignal.timeout(8000),
            }).catch((err) => console.error("History save failed:", err));
          }
          return new Response(JSON.stringify({ source, target: targetLang, text, translation: result }), {
            status: 200,
            headers: { "content-type": "application/json" },
          });
        }
      }
      return new Response(JSON.stringify({ detail: "Translation unavailable for this language pair right now." }), {
        status: 400,
        headers: { "content-type": "application/json" },
      });
    } catch (e) {
      return new Response(JSON.stringify({ detail: "Translation service error." }), {
        status: 500,
        headers: { "content-type": "application/json" },
      });
    }
  }

  // Proxy all other requests to the Django backend
  const backendUrl = `${backend}${apiPath}${incomingUrl.search}`;
  const headers = new Headers(request.headers);
  headers.delete("host");

  const response = await fetch(backendUrl, {
    method: request.method,
    headers,
    body: request.method === "GET" || request.method === "HEAD" ? undefined : await request.text(),
    signal: AbortSignal.timeout(15000),
  });

  return new Response(response.body, {
    status: response.status,
    headers: {
      "content-type": response.headers.get("content-type") || "application/json",
    },
  });
};
