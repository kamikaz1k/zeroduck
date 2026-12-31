"""Predetermined keys on the compacted CELLxGENE snapshot."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    key: int
    group: bool
    limit: int = 0
    column: str = "cell_id"

    def __post_init__(self):
        if self.column != "cell_id" and (
            self.column != "value_count" or not self.group or self.limit
        ):
            raise ValueError("unsupported map projection")

    @property
    def control(self):
        args = [self.key, self.group, self.limit]
        if self.column != "cell_id":
            args.append(self.column)
        return args

    @property
    def sql(self):
        query = "SELECT " + (
            self.column + ",COUNT(*) n" if self.group else "COUNT(*),SUM(value_count)"
        )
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
