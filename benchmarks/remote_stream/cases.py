"""Predetermined keys on the compacted CELLxGENE snapshot."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    key: int
    group: bool
    limit: int = 0

    @property
    def sql(self):
        query = "SELECT " + ("cell_id,COUNT(*) n" if self.group else "COUNT(*),SUM(value_count)")
        query += f" FROM t WHERE feature_id={self.key}"
        if self.group:
            query += " GROUP BY 1 ORDER BY 2 DESC,1"
            if self.limit:
                query += f" LIMIT {self.limit}"
        return query


CASES = {
    "absent": Case(-1, False),
    "rare": Case(6975, False),
    "selective": Case(2085, True, 10),
    "all": Case(1805, True, 10),
    "full-output": Case(1805, True),
    "spread": Case(16383, True),
}
