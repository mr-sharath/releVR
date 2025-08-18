/* eslint-disable @next/next/no-img-element */

"use client";

import { useMemo, useState } from "react";

type Hit = {
  sku: string;
  title: string;
  brand: string;
  category: string;
  price: number;
  image_url: string;
  score: number;
  why: string;
};

const STOPWORDS = new Set(["for", "the", "a", "an", "and", "of", "to", "vr"]);

function highlightHTML(text: string, query: string) {
  const terms = query
    .toLowerCase()
    .split(/[^a-z0-9+]/i)
    .map(s => s.trim())
    .filter(s => s && !STOPWORDS.has(s));
  if (!terms.length) return text;

  // Escape regex special chars
  const escaped = terms.map(t => t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  const re = new RegExp("(" + escaped.join("|") + ")", "ig");
  return text.replace(
    re,
    '<mark class="bg-yellow-200 rounded px-0.5">$1</mark>'
  );
}

export default function Home() {
  const [q, setQ] = useState("case for ps vr2");
  const [device, setDevice] = useState("PS VR2");
  const [maxPrice, setMaxPrice] = useState<string>("40");
  const [hits, setHits] = useState<Hit[]>([]);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  const API = process.env.NEXT_PUBLIC_API_BASE;

  async function search(e?: React.FormEvent) {
    e?.preventDefault();
    setLoading(true);
    setErr(null);
    setHits([]);
    try {
      const params = new URLSearchParams({ q, device, k: "12" });
      if (maxPrice) params.set("max_price", maxPrice);
      const res = await fetch(`${API}/search?` + params.toString(), { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data: { hits?: Hit[] } = await res.json();
      setHits(data.hits ?? []);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Search failed";
      setErr(msg);
    } finally {
      setLoading(false);
    }

  }

  const titleHighlighter = useMemo(() => (t: string) => ({
    __html: highlightHTML(t, q),
  }), [q]);

  return (
    <main className="min-h-screen bg-neutral-50">
      <div className="mx-auto max-w-6xl p-6">
      <div  className="flex justify-center"> 
        <header className="mb-4">
          <h1 className="text-2xl font-semibold text-neutral-900">
            VR Headset Accessories— Discovery MVP
          </h1>
          <h1 className="text-sm text-neutral-600">
            Multimodal semantic search with device fit & price filters
          </h1>
        </header>
      </div>


        {/* Search Bar */}
        <form
          onSubmit={search}
          className="grid gap-3 md:grid-cols-[1fr,220px,160px,140px] bg-white p-4 rounded-2xl shadow-md border border-neutral-200"
        >
          <input
            className="rounded-xl px-3 py-2 bg-white border border-neutral-300 text-neutral-900 placeholder:text-neutral-500 focus:outline-none focus:ring-2 focus:ring-black"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Search (e.g., head strap for quest 3)"
          />
          <select
            className="rounded-xl px-3 py-2 bg-white border border-neutral-300 text-neutral-900 focus:outline-none focus:ring-2 focus:ring-black"
            value={device}
            onChange={(e) => setDevice(e.target.value)}
          >
            <option>Meta Quest 3</option>
            <option>PS VR2</option>
            <option>PICO 4</option>
            <option>DPVR E4</option>
          </select>
          <input
            className="rounded-xl px-3 py-2 bg-white border border-neutral-300 text-neutral-900 placeholder:text-neutral-500 focus:outline-none focus:ring-2 focus:ring-black"
            value={maxPrice}
            onChange={(e) => setMaxPrice(e.target.value)}
            placeholder="Max price"
            inputMode="numeric"
          />
          <button
            type="submit"
            className="bg-black text-white rounded-xl px-4 py-2 font-medium hover:bg-neutral-900 transition"
            disabled={loading}
          >
            {loading ? "Searching…" : "Search"}
          </button>
        </form>

        {err && <div className="mt-4 text-red-600">{err}</div>}

        {/* Results */}
        <div className="mt-6 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {hits.map((h) => (
            <article
              key={h.sku}
              className="bg-white rounded-2xl shadow-sm border border-neutral-200 overflow-hidden hover:shadow-md transition"
            >
              {/* If you later switch to next/image, remember to allow remote domains in next.config */}
              <img
                src={h.image_url}
                alt={h.title}
                className="w-full h-48 object-cover"
                loading="lazy"
              />
              <div className="p-4">
                <div className="flex items-center gap-2 text-xs text-neutral-600">
                  <span className="inline-flex items-center rounded-full bg-neutral-100 px-2 py-0.5">
                    {h.brand}
                  </span>
                  <span>•</span>
                  <span className="inline-flex items-center rounded-full bg-neutral-100 px-2 py-0.5">
                    {h.category}
                  </span>
                </div>

                <h3
                  className="mt-2 text-base font-semibold leading-snug text-neutral-900"
                  dangerouslySetInnerHTML={titleHighlighter(h.title)}
                />

                <div className="mt-2 text-lg font-bold text-neutral-900">
                  ${h.price.toFixed(2)}
                </div>

                <div className="mt-2 text-xs text-neutral-600">
                  {h.why || "semantic match"}
                </div>
              </div>
            </article>
          ))}
        </div>

        {!loading && hits.length === 0 && (
          <div className="mt-8 text-neutral-600">No results yet — try searching.</div>
        )}
      </div>
    </main>
  );
}
