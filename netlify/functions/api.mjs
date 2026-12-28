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

  const target = `${backend}${apiPath}${incomingUrl.search}`;
  const headers = new Headers(request.headers);
  headers.delete("host");

  const response = await fetch(target, {
    method: request.method,
    headers,
    body: request.method === "GET" || request.method === "HEAD" ? undefined : await request.text(),
  });

  return new Response(response.body, {
    status: response.status,
    headers: {
      "content-type": response.headers.get("content-type") || "application/json",
    },
  });
};
