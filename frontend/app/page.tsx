"use client";

import { useState } from "react";
import { SearchForm } from "../components/SearchForm";
import type { SearchResult, SearchRequest } from "../services/api";
import { searchDetails } from "../services/api";

export default function Page() {
  const [results, setResults] = useState<SearchResult[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSearch = async (request: SearchRequest) => {
    setIsLoading(true);
    setError(null);

    try {
      const response = await searchDetails(request);
      setResults(response.results);
      if (response.results.length === 0) {
        setError("No results – please enter a query or context that matches available details.");
      }
    } catch (err) {
      const message =
        err instanceof Error ? err.message : "Unexpected error performing search.";
      setError(message);
      setResults([]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <main style={{ padding: "2rem", maxWidth: 800, margin: "0 auto" }}>
      <h1>Architectural Detail Search</h1>
      <p style={{ marginBottom: "1.5rem" }}>
        Search details by text query and optional context (host element, adjacent element, exposure).
      </p>

      <SearchForm onSearch={handleSearch} isLoading={isLoading} error={error} />

      <section style={{ marginTop: "2rem" }}>
        {results.length > 0 && (
          <>
            <h2>Results</h2>
            <ul style={{ listStyle: "none", padding: 0, marginTop: "1rem", display: "flex", flexDirection: "column", gap: "1rem" }}>
              {results.map((result) => (
                <li
                  key={result.detail_id}
                  style={{ border: "1px solid #ccc", borderRadius: 4, padding: "0.75rem 1rem" }}
                >
                  <div style={{ fontWeight: 600 }}>{result.title}</div>
                  <div style={{ fontSize: "0.9rem", marginTop: "0.25rem" }}>
                    Score: {result.score}
                  </div>
                  <div style={{ fontSize: "0.9rem", marginTop: "0.25rem" }}>
                    {result.explanation}
                  </div>
                </li>
              ))}
            </ul>
          </>
        )}
      </section>
    </main>
  );
}

