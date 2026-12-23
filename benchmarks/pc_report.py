import collections,sys
counts={}
for line in open(sys.argv[1]):
    if line.strip().isalpha():
        name=line.strip()
        counts[name]=collections.Counter()
    else:
        pc=int(line)
        assert pc%4==0 and 0x400078<=pc<0x405000
        counts[name][(pc-0x400078)//4]+=1
for name,c in counts.items():
    def stage(i):
        if 2061<=i<=2071:return 'measure selection'
        if 2072<=i<=2091:return 'group aggregates'
        if 1987<=i<=2037 or 4692<=i<=4719:return 'group lookup and references'
        if 4683<=i<=4691 or 1909<=i<=1938 or 1980<=i<=1986 or 2092<=i<=2099:return 'predicate'
        if 3766<=i<=4006 or 4068<=i<=4195:return 'Huffman'
        if 3176<=i<=3761 or 4007<=i<=4009 or 4259<=i<=4331 or 4623<=i<=4634:return 'other Zstd'
        if 730<=i<=840 or 1445<=i<=1458 or 4196<=i<=4242 or 4257<=i<=4258 or 4449<=i<=4501 or 4533<=i<=4543:return 'dictionary'
        if 180<=i<=246 or 436<=i<=444 or 608<=i<=623 or 4243<=i<=4256:return 'levels'
        if 500<=i<=526 or 581<=i<=604 or 958<=i<=975 or 1696<=i<=1749 or 1900<=i<=1938 or 1980<=i<=2099 or 4332<=i<=4390 or 4502<=i<=4532 or 4557<=i<=4590 or 4655<=i<=4674:return 'rows'
        if 1244<=i<=1355 or 1664<=i<=1695 or 4544<=i<=4556:return 'Snappy'
        return 'other'
    groups=collections.Counter()
    for i,n in c.items():groups[stage(i)]+=n
    print(name,sum(c.values()),{k:round(100*v/sum(c.values()),1) for k,v in groups.most_common()},c.most_common(6))
