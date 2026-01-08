import { NextResponse } from "next/server";

export const runtime = "nodejs";

export async function POST(req: Request) {
  const baseUrl = process.env.PY_BACKEND_URL ?? "http://localhost:8000";

  let body: unknown;
  try {
    body = await req.json();
  } catch {
    return NextResponse.json({ error: "Invalid JSON" }, { status: 400 });
  }

  const upstream = await fetch(`${baseUrl.replace(/\/$/, "")}/chat`, {
    method: "POST",
    headers: {
      "content-type": "application/json",
    },
    body: JSON.stringify(body),
  });

  const text = await upstream.text();

  // Pass-through status and content-type if possible.
  const contentType = upstream.headers.get("content-type") ?? "application/json";
  return new NextResponse(text, {
    status: upstream.status,
    headers: {
      "content-type": contentType,
    },
  });
}
