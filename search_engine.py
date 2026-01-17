from typing import List, Tuple
from models import Note


class SearchEngine:
    def __init__(self, case_sensitive: bool = False):
        self.case_sensitive = case_sensitive

    def _norm(self, text: str) -> str:
        return text if self.case_sensitive else text.lower()

    def search(self, notes: List[Note], query: str) -> List[Tuple[Note, int]]:
        q = self._norm(query.strip())
        if not q:
            return [(n, 0) for n in notes]

        results = []
        for n in notes:
            score = 0
            if q in self._norm(n.title):
                score += 20
            if q in self._norm(n.content):
                score += n.content.lower().count(q) * 2
            score += sum(10 for t in n.tags if q in self._norm(t))

            if score > 0:
                results.append((n, score))

        return sorted(results, key=lambda x: x[1], reverse=True)

    def filter_by_tags(
        self, notes: List[Note], tags: List[str], match_all: bool = False
    ) -> List[Note]:
        target_tags = {t.lower() for t in tags}
        if match_all:
            return [
                n for n in notes if target_tags.issubset({t.lower() for t in n.tags})
            ]
        return [
            n for n in notes if target_tags.intersection({t.lower() for t in n.tags})
        ]
