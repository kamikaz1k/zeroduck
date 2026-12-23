fhv=[f'fhv/{n:02}.parquet' for n in range(1,13)]
yellow=[f'yellow/{n:02}.parquet' for n in range(1,13)]
hits=[f'hits/{n}.parquet' for n in range(100)]
cases={
    'hits':('RegionID','lt',100,'ResolutionWidth',False,hits[:8]),
    'hitsgroup':('RegionID','lt',100,'ResolutionWidth',True,hits[:8]),
    'taxi':('PULocationID','lt',100,'passenger_count',False,yellow),
    'taxigroup':('PULocationID','lt',100,'passenger_count',True,yellow),
    'null':('PUlocationID','nu',0,'DOlocationID',False,fhv),
    'dense':('PUlocationID','ge',10,'DOlocationID',True,fhv),
    'one':('PULocationID','lt',100,'cents',False,['yellow_one.parquet']),
    'zoneeq':('PULocationID','eq',132,'passenger_count',False,yellow),
    'width':('ResolutionWidth','ge',1440,'RegionID',False,hits[:8]),
    'click':('RegionID','lt',100,'ResolutionWidth',False,hits),
    'clickgroup':('RegionID','lt',100,'ResolutionWidth',True,hits),
}
