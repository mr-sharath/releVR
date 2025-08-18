"use client";

import { useState } from "react";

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

export default function Home() {
  const [q, setQ] = useState("head strap for quest 3");
  const [device, setDevice] = useState("Meta Quest 3");
  const [maxPrice, setMaxPrice] = useState<string>("");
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
      const params = new URLSearchParams({
        q,
        device,
        k: "8",
      });
      if (maxPrice) params.set("max_price", maxPrice);

      const res = await fetch(`${API}/search?` + params.toString(), { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      setHits(data.hits || []);
    } catch (e: any) {
      setErr(e.message || "Search failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen bg-gray-50">
      <div className="mx-auto max-w-5xl p-6">
        <h1 className="text-2xl font-semibold mb-4">VR Super Store – Discovery MVP</h1>

        <form onSubmit={search} className="grid gap-3 md:grid-cols-4 bg-white p-4 rounded-2xl shadow">
          <input
            className="border rounded-xl px-3 py-2 md:col-span-2"
            value={q}
            onChange={e => setQ(e.target.value)}
            placeholder="Search (e.g., case for ps vr2)"
          />
          <select
            className="border rounded-xl px-3 py-2"
            value={device}
            onChange={e => setDevice(e.target.value)}
          >
            <option>Meta Quest 3</option>
            <option>PS VR2</option>
            <option>PICO 4</option>
            <option>DPVR E4</option>
          </select>
          <input
            className="border rounded-xl px-3 py-2"
            value={maxPrice}
            onChange={e => setMaxPrice(e.target.value)}
            placeholder="Max price (optional)"
            inputMode="numeric"
          />
          <button
            type="submit"
            className="mt-2 md:mt-0 md:col-span-4 w-full md:w-auto bg-black text-white rounded-xl px-4 py-2"
            disabled={loading}
          >
            {loading ? "Searching..." : "Search"}
          </button>
        </form>

        {err && <div className="mt-4 text-red-600">{err}</div>}

        <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {hits.map((h) => (
            <div key={h.sku} className="bg-white rounded-2xl shadow overflow-hidden">
              <img src={h.image_url} alt={h.title} className="w-full h-48 object-cover" />
              <div className="p-4">
                <div className="text-sm text-gray-500">{h.brand} · {h.category}</div>
                <div className="font-medium mt-1">{h.title}</div>
                <div className="mt-2 font-semibold">${h.price.toFixed(2)}</div>
                <div className="mt-2 text-xs text-gray-600">{h.why || "semantic match"}</div>
              </div>
            </div>
          ))}
        </div>

        {!loading && hits.length === 0 && (
          <div className="mt-6 text-gray-500">No results yet — try searching.</div>
        )}
      </div>
    </main>
  );
}
