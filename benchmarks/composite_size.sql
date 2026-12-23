SET threads=8;
SET memory_limit='1800MB';
SET temp_directory='/tmp/spill';
CREATE VIEW src AS SELECT SearchPhrase p,SearchEngineID k,UserID u FROM read_parquet('hits/*.parquet',binary_as_string=true) WHERE SearchPhrase<>'';
SELECT count(*) AS selected,count(k) AS defined,count(DISTINCT k) AS engines FROM src;
SELECT count(*) AS phrases,max(n) AS max_users,sum(n) AS pairs,sum(((octet_length(encode(p))+71)//8)*8) AS key_bytes FROM (SELECT p,count(DISTINCT u) AS n FROM src GROUP BY p);
SELECT count(*) AS composites,max(n) AS hottest,count(*)*32 AS record_bytes FROM (SELECT p,k,count(*) AS n FROM src GROUP BY p,k);
