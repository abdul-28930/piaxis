export type SearchRequest = {
  query?: string;
  host_element?: string;
  adjacent_element?: string;
  exposure?: string;
};

export type SearchResult = {
  detail_id: number;
  title: string;
  score: number;
  explanation: string;
};

export type SearchResponse = {
  results: SearchResult[];
};

const BASE_URL = "http://localhost:8000";

export async function searchDetails(
  body: SearchRequest
): Promise<SearchResponse> {
  const response = await fetch(`${BASE_URL}/search`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(body),
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(
      `Search request failed with status ${response.status}: ${text || "Unknown error"}`
    );
  }

  const data = (await response.json()) as SearchResponse;
  return data;
}

