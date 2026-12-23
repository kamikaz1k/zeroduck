"""Boundary, retry and predicate state checks for string containment."""
import random

import pyarrow as pa
import pyarrow.parquet as pq


def substring_probes(out, check):
    rng = random.Random(875)
    words = ('a', 'aa', 'aba', 'aaa', 'abac', 'abaaab', 'abaaaaac', 'abcdeaa',
             'X' * 16 + 'Y', 'z' * 32 + 'w', '雪あ雪', 'été', 'просмотр')
    values = []
    for word in words:
        for n in (0, 1, 2, 14, 15, 16, 17, 30, 31, 32, 33, 46, 47, 48, 63, 64, 65):
            # Same endpoints with wrong interior, then a late real match.
            near = word[:1] + '_' + word[2:]
            prefix = ('ab' * 40)[:n]
            values.extend((prefix + word, prefix + word[:-1], near * 6 + word,
                           near * 4 + word[:-1], word + '\0' + prefix, near * 7))
    rng.shuffle(values)
    names = []
    for i in range(4):
        name = f'contains-boundary-{i}'
        names.append(name)
        rows = [None if i & 1 and j % 23 == 0 else s for j, s in enumerate(values)]
        data = pa.table({'s': rows, 't': rows[::-1], 'k': [j % 5 for j in range(len(rows))]})
        path = out / (name + '.parquet')
        pq.write_table(data, path, use_dictionary=i >= 2, compression='NONE' if i & 1 else 'SNAPPY',
                       data_page_version='2.0' if i in (0, 3) else '1.0', row_group_size=501,
                       data_page_size=2048, write_batch_size=31, write_page_checksum=True)
        assert pq.read_table(path, page_checksum_verification=True).equals(data)
    files = ' '.join(names)
    for word in words:
        hit = f"contains(s,'{word}')"
        for mode in ('@', '+@', '^@'):
            check(files, 's', 'contains', ':' + word, '*', mode, hit)
        check(files, 's', 'contains', ':' + word, '%', '+@', hit)
        check(files, 's', 'contains', ':' + word, '*', '^#', hit,
              prefix='--by s', group='s', binary=True)
        check(files, 's', 'contains', ':' + word, '*', '+@',
              f"({hit} AND contains(t,'雪あ雪')) OR k=1",
              prefix='--and t contains :雪あ雪 --or k eq 1')
