from typing import List, Tuple
from models import Note


class SearchEngine:
    def __init__(self, case_sensitive: bool = False):
        self.case_sensitive = case_sensitive

    def _normalize(self, text: str) -> str:
        return text if self.case_sensitive else text.lower()

    def search(self, notes: List[Note], query: str) -> List[Tuple[Note, int]]:
        q = self._normalize(query.strip())
        if not q:
            return [(n, 0) for n in notes]

        results = []
        for note in notes:
            score = 0

            title_norm = self._normalize(note.title)
            content_norm = self._normalize(note.content)

            if q in title_norm:
                score += 20

            if q in content_norm:
                score += content_norm.count(q) * 2

            for tag in note.tags:
                if q in self._normalize(tag):
                    score += 10

            if score > 0:
                results.append((note, score))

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
