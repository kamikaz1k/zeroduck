"""Exact scaled output, integer cutoffs and malformed metadata."""

def exercise_decimal(out,db,check):
    for precision,scale in [(9,2),(15,2),(18,0),(18,9),(18,18)]:
        name=f'dec{precision}s{scale}'
        path=out/(name+'.parquet')
        integer=10**(precision-scale)
        big=str(10**precision-1).zfill(scale+1)
        if scale: big=big[:-scale]+'.'+big[-scale:]
        unit='0.'+'0'*(scale-1)+'1' if scale else '1'
        db.execute(f"""COPY (SELECT (i%5)::INT k,
                   CAST(CASE i%6 WHEN 0 THEN NULL WHEN 1 THEN '-{unit}' WHEN 2 THEN '{unit}'
                   WHEN 3 THEN '-{big}' WHEN 4 THEN '{big}' ELSE '0' END AS DECIMAL({precision},{scale})) m
                   FROM range(601) t(i)) TO '{path}' (FORMAT PARQUET, COMPRESSION SNAPPY)""")
        for mode in ('simple','@','+@','^@','#','+#','^#'):
            check(name+' '+name,'k','ge',0,'m',mode,'k>=0')
            check(name,'k','gt',9,'m',mode,'false')
        for mode in ('@','+@','^@'):
            check(name+' '+name,'m','lt',0,'m',mode,'m<0')
            check(name,'m','ge',0,'k',mode,'m>=0')
            check(name,'m','nn',0,'m',mode,'m IS NOT NULL')
        if scale and integer>1:
            check(name+' '+name,'m','ge',1,'m','+@','m>=1')
            check(name,'m','le',-1,'m','@','m<=-1')
        if scale:
            check(name,'m','ge',9223372036854775807,'m','@')
            check(name,'m','ge','0&lt2','m','@','m>=0 AND m<2')
        check(name,'m','nn',0,'m','#')
        if precision==15:
            # Preserve compact field IDs and reject inconsistent scales.
            src=path.read_bytes()
            sig=bytes.fromhex('250a1504151e2c5c1504151e000000')
            pos=src.rindex(sig)
            for kind,a,b in [('disagree',4,6),('scale',32,32),('odd',5,5)]:
                data=bytearray(src)
                data[pos+3]=a
                data[pos+9]=b
                (out/f'dec-{kind}.parquet').write_bytes(data)
                check('dec-'+kind,'k','ge',0,'m','@')
    # An extended aggregate crosses signed 64 bits without losing a cent.
    db.execute(f"""COPY (SELECT 1::INT k, '9999999999999999.99'::DECIMAL(18,2) m
        FROM range(40)) TO '{out/'dec-wide.parquet'}' (FORMAT PARQUET)""")
    check('dec-wide','k','ge',0,'m','simple')
    for mode in ('@','+@','^@','#'):
        check('dec-wide dec-wide','k','ge',0,'m',mode,'true')
