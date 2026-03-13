from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Any, Dict, List, Optional

from .data import get_all_details, get_usage_rules_by_detail_id


@dataclass
class SearchResultInternal:
    detail_id: int
    title: str
    score: int
    explanation: str


def _normalize(text: Optional[str]) -> str:
    if not text:
        return ""
    return text.strip().lower()


def _tokenize_query(query: str) -> List[str]:
    return [token for token in query.split() if token]


def _best_similarity(a: str, candidates: List[str]) -> float:
    best = 0.0
    for candidate in candidates:
        ratio = SequenceMatcher(None, a, candidate).ratio()
        if ratio > best:
            best = ratio
    return best


def search_details(
    query: Optional[str],
    host_element: Optional[str],
    adjacent_element: Optional[str],
    exposure: Optional[str],
) -> List[Dict[str, Any]]:
    details = get_all_details()
    rules_by_id = get_usage_rules_by_detail_id()

    normalized_query = _normalize(query)
    query_tokens = _tokenize_query(normalized_query) if normalized_query else []

    host_norm = _normalize(host_element)
    adjacent_norm = _normalize(adjacent_element)
    exposure_norm = _normalize(exposure)

    # If absolutely no signal is provided, return empty list
    if not query_tokens and not host_norm and not adjacent_norm and not exposure_norm:
        return []

    results: List[SearchResultInternal] = []

    for detail in details:
        title = detail["title"]
        title_norm = _normalize(title)
        description_norm = _normalize(detail.get("description", ""))
        tags: List[str] = [str(t).lower() for t in detail.get("tags", [])]

        text_score = 0
        fuzzy_score = 0
        context_score = 0
        explanation_parts: List[str] = []

        # Text matching: title, tags, description
        if query_tokens:
            title_hits = 0
            tag_hits = 0
            desc_hits = 0

            for token in query_tokens:
                if token in title_norm:
                    text_score += 3
                    title_hits += 1
                if any(token == tag or token in tag for tag in tags):
                    text_score += 2
                    tag_hits += 1
                if token in description_norm:
                    text_score += 1
                    desc_hits += 1

            if title_hits:
                explanation_parts.append("matched query in title")
            if tag_hits:
                explanation_parts.append("matched query in tags")
            if desc_hits:
                explanation_parts.append("matched query in description")

            # Fuzzy matching (only if we have a query)
            words_for_fuzzy: List[str] = []
            words_for_fuzzy.extend(title_norm.split())
            words_for_fuzzy.extend(description_norm.split())
            words_for_fuzzy.extend(tags)

            fuzzy_hits_strong = 0
            fuzzy_hits_weak = 0

            for token in query_tokens:
                similarity = _best_similarity(token, words_for_fuzzy)
                if similarity >= 0.8:
                    fuzzy_score += 2
                    fuzzy_hits_strong += 1
                elif similarity >= 0.6:
                    fuzzy_score += 1
                    fuzzy_hits_weak += 1

            if fuzzy_hits_strong or fuzzy_hits_weak:
                explanation_parts.append("fuzzy match on text")

        # Context matching
        rule = rules_by_id.get(detail["id"])
        if rule:
            rule_host = _normalize(rule.get("host_element", ""))
            rule_adjacent = _normalize(rule.get("adjacent_element", ""))
            rule_exposure = _normalize(rule.get("exposure", ""))

            if host_norm and host_norm == rule_host:
                context_score += 4
                explanation_parts.append(f"host_element={rule['host_element']}")
            if adjacent_norm and adjacent_norm == rule_adjacent:
                context_score += 3
                explanation_parts.append(f"adjacent_element={rule['adjacent_element']}")
            if exposure_norm and exposure_norm == rule_exposure:
                context_score += 2
                explanation_parts.append(f"exposure={rule['exposure']}")

        total_score = text_score + fuzzy_score + context_score

        # Keep all results so we can return best 5 even if scores are low
        explanation = ""
        if explanation_parts:
            # De-duplicate while preserving order
            seen: set[str] = set()
            unique_parts: List[str] = []
            for part in explanation_parts:
                if part not in seen:
                    unique_parts.append(part)
                    seen.add(part)
            explanation = "; ".join(unique_parts)

        results.append(
            SearchResultInternal(
                detail_id=detail["id"],
                title=title,
                score=int(total_score),
                explanation=explanation or "low relevance match",
            )
        )

    # Sort by score descending, then by title for stability
    results.sort(key=lambda r: (-r.score, r.title))

    top_results = results[:5]
    return [
        {
            "detail_id": r.detail_id,
            "title": r.title,
            "score": r.score,
            "explanation": r.explanation,
        }
        for r in top_results
    ]

