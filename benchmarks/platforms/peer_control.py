"""DuckDB control for an independently selected map key in an S18 job.

Only included in the lab image. The original control and its receipt hash
are unchanged. After a map, both keys use the same integer/count schema.
"""

from duck_control import Duck, db_args, relation
from native import Native
from r2_pages import check


class ValueControl:
    stats = staticmethod(Duck.stats)

    def __init__(self, original):
        self.case = original.case
        self.db = original.db
        self.image = original.image

    def partial(self, sql, paths, groups, scratch, work):
        check(
            self.case.group is True
            and self.case.limit == 0
            and self.case.column == "value_count"
            and self.case.sql == sql,
            "expected a grouped value projection",
        )
        statement = (
            f"SELECT value_count,count(*) FROM {relation(paths)} "
            f"WHERE feature_id={self.case.key} GROUP BY 1"
        )
        return Native(db_args(self.db, statement, scratch=scratch, work=work)), b""
