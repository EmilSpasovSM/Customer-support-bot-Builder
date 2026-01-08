"use client";

import { FormEvent, useMemo, useState } from "react";

type Role = "user" | "assistant";

type ChatMessage = {
  id: string;
  role: Role;
  text: string;
};

type ChatApiResponse = {
  text: string;
  route: string;
  retrieved_product_ids: string[];
  tool_call?: unknown;
  raw?: unknown;
};

function uid() {
  return `${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

export default function Home() {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: uid(),
      role: "assistant",
      text: "Hi — I’m Auralis support. Ask about products or order status.",
    },
  ]);
  const [input, setInput] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [lastResult, setLastResult] = useState<ChatApiResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const finalReportText = useMemo(() => {
    if (lastResult?.text) return lastResult.text;
    const lastAssistant = [...messages].reverse().find((m) => m.role === "assistant");
    return lastAssistant?.text ?? "";
  }, [lastResult, messages]);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    const text = input.trim();
    if (!text || isSending) return;

    setError(null);
    setLastResult(null);

    const userMsg: ChatMessage = { id: uid(), role: "user", text };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");

    setIsSending(true);
    try {
      const resp = await fetch("/api/chat", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ text }),
      });

      if (!resp.ok) {
        const t = await resp.text();
        throw new Error(t || `Request failed: ${resp.status}`);
      }

      const data = (await resp.json()) as ChatApiResponse;
      setLastResult(data);

      const assistantMsg: ChatMessage = { id: uid(), role: "assistant", text: data.text };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setIsSending(false);
    }
  }

  return (
    <div className="min-h-screen bg-zinc-50 text-zinc-900">
      <div className="mx-auto grid max-w-6xl grid-cols-1 gap-4 p-4 md:grid-cols-[1fr_360px]">
        <main className="rounded-lg border border-zinc-200 bg-white">
          <div className="border-b border-zinc-200 p-4">
            <h1 className="text-lg font-semibold">Auralis Support (MVP)</h1>
            <p className="text-sm text-zinc-500">Non-streaming chat. Single-turn agent wrapped by FastAPI.</p>
          </div>

          <div className="h-[70vh] overflow-y-auto p-4">
            <ul className="space-y-3">
              {messages.map((m) => (
                <li key={m.id} className={m.role === "user" ? "text-right" : "text-left"}>
                  <div
                    className={
                      "inline-block max-w-[85%] whitespace-pre-wrap rounded-lg px-3 py-2 text-sm " +
                      (m.role === "user"
                        ? "bg-zinc-900 text-white"
                        : "bg-zinc-100 text-zinc-900")
                    }
                  >
                    {m.text}
                  </div>
                </li>
              ))}
            </ul>
          </div>

          <div className="border-t border-zinc-200 p-4">
            {error ? (
              <div className="mb-3 rounded-md border border-red-200 bg-red-50 p-2 text-sm text-red-800">
                {error}
              </div>
            ) : null}

            <form onSubmit={onSubmit} className="flex gap-2">
              <input
                className="flex-1 rounded-md border border-zinc-300 px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-zinc-900/20"
                placeholder="Type your message…"
                value={input}
                onChange={(e) => setInput(e.target.value)}
              />
              <button
                type="submit"
                disabled={isSending}
                className="rounded-md bg-zinc-900 px-4 py-2 text-sm font-medium text-white disabled:opacity-60"
              >
                {isSending ? "Sending…" : "Send"}
              </button>
            </form>
          </div>
        </main>

        <aside className="rounded-lg border border-zinc-200 bg-white">
          <div className="border-b border-zinc-200 p-4">
            <h2 className="text-sm font-semibold text-zinc-900">Final report</h2>
            <p className="text-xs text-zinc-500">Assistant output + retrieval metadata.</p>
          </div>

          <div className="space-y-4 p-4">
            <section>
              <div className="mb-1 text-xs font-medium text-zinc-500">Route</div>
              <div className="text-sm">{lastResult?.route ?? "—"}</div>
            </section>

            <section>
              <div className="mb-1 text-xs font-medium text-zinc-500">Retrieved product IDs</div>
              {lastResult?.retrieved_product_ids?.length ? (
                <ul className="list-inside list-disc text-sm">
                  {lastResult.retrieved_product_ids.map((id) => (
                    <li key={id}>{id}</li>
                  ))}
                </ul>
              ) : (
                <div className="text-sm text-zinc-500">—</div>
              )}
            </section>

            <section>
              <div className="mb-1 text-xs font-medium text-zinc-500">Assistant text</div>
              <div className="whitespace-pre-wrap rounded-md bg-zinc-50 p-3 text-sm text-zinc-900">
                {finalReportText || "—"}
              </div>
            </section>
          </div>
        </aside>
      </div>
    </div>
  );
}
