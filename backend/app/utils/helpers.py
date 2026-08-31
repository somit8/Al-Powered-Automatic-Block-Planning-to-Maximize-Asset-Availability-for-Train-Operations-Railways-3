"""
COMPASS Utilities Package
Common utility functions
"""

from typing import Any, Dict, List


def paginate_results(results: List[Any], page: int, page_size: int) -> Dict[str, Any]:
    """
    Paginate a list of results.

    Args:
        results: List of items to paginate
        page: Page number (1-indexed)
        page_size: Number of items per page

    Returns:
        Dictionary with paginated results and metadata
    """
    total = len(results)
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size

    return {
        "items": results[start_idx:end_idx],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size if page_size > 0 else 0
    }


def build_filter_string(filters: Dict[str, Any]) -> str:
    """
    Build a filter string for logging.

    Args:
        filters: Dictionary of filter key-value pairs

    Returns:
        Formatted filter string
    """
    active_filters = {k: v for k, v in filters.items() if v is not None}
    if not active_filters:
        return "no filters"

    return ", ".join(f"{k}={v}" for k, v in active_filters.items())
