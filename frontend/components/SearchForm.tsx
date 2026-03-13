"use client";

import { useState, FormEvent } from "react";
import type { SearchRequest } from "../services/api";

type Props = {
  onSearch: (request: SearchRequest) => void | Promise<void>;
  isLoading?: boolean;
  error?: string | null;
};

export function SearchForm({ onSearch, isLoading, error }: Props) {
  const [query, setQuery] = useState("");
  const [hostElement, setHostElement] = useState("");
  const [adjacentElement, setAdjacentElement] = useState("");
  const [exposure, setExposure] = useState("");

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();

    const request: SearchRequest = {};
    if (query.trim()) request.query = query.trim();
    if (hostElement) request.host_element = hostElement;
    if (adjacentElement) request.adjacent_element = adjacentElement;
    if (exposure) request.exposure = exposure;

    void onSearch(request);
  };

  return (
    <form onSubmit={handleSubmit} className="form-root">
      <div>
        <label>
          Query
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="window drip"
            className="form-input"
          />
        </label>
      </div>

      <div>
        <label>
          Host Element
          <select
            value={hostElement}
            onChange={(e) => setHostElement(e.target.value)}
            className="form-select"
          >
            <option value="">Select host element</option>
            <option value="Window">Window</option>
            <option value="External Wall">External Wall</option>
            <option value="Internal Wall">Internal Wall</option>
          </select>
        </label>
      </div>

      <div>
        <label>
          Adjacent Element
          <select
            value={adjacentElement}
            onChange={(e) => setAdjacentElement(e.target.value)}
            className="form-select"
          >
            <option value="">Select adjacent element</option>
            <option value="External Wall">External Wall</option>
            <option value="Slab">Slab</option>
            <option value="Floor">Floor</option>
          </select>
        </label>
      </div>

      <div>
        <label>
          Exposure
          <select
            value={exposure}
            onChange={(e) => setExposure(e.target.value)}
            className="form-select"
          >
            <option value="">Select exposure</option>
            <option value="External">External</option>
            <option value="Internal">Internal</option>
          </select>
        </label>
      </div>

      {error ? (
        <div className="form-error">{error}</div>
      ) : null}

      <button type="submit" disabled={isLoading} className="form-button">
        {isLoading ? "Searching..." : "Search"}
      </button>
    </form>
  );
}

