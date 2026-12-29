#!/bin/bash
# A separate optional ZeroLang index image. Keep the same allocator,
# radix passes, output, exact I/O, varint and raw Snappy routines.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
test "$(shasum -a 256 ingest.hex | cut -d' ' -f1)" = d31ed9d1b37459c9308b19f5ae67f3587e19bcff966775eafeeb925fec1a8c98
test "$(shasum -a 256 ../table-v1.hex | cut -d' ' -f1)" = 35964bc5b61275942cf67a99337ec09a338d01619e3b62f079f36d0565fb16d1
# ELF file and memory sizes are 176 + 309*4. Replace only header
# validation and the loop back edge, retaining ingest.hex word offsets.
echo '; u32 count, u32 compressed size, raw Snappy body. Output as in ingest.hex.'
sed -n '/^7f454c46/,/^; 0 map/{s/2003000000000000/8405000000000000/g;p;}' ingest.hex
awk '/^; 0 map/{on=1} !on||/^;/{next}
  {for(i=1;i<=NF;i++){if(n<24)print $i;n++}} END{if(n!=156)exit 2}' ingest.hex
cat snappy.hex
awk '/^; 0 map/{on=1} !on||/^;/{next}
  {for(i=1;i<=NF;i++){if(n>=46)print (n==51?"63ffff54":$i);n++}} END{if(n!=156)exit 2}' ingest.hex
# Original word numbers in table-v1.hex. Retarget disjoint ranges and the
# single failure exit at 16. x30 fits in the upper half of the consumed
# header slot at sp+8. No change to the decoding or bounds comparisons.
awk 'BEGIN{
    w[79]="22eeff54";w[88]="68ffff17"
    w[1244]="fe0700f9";w[1247]="68ecff54";w[1250]="ecffff97";w[1252]="c1ebff54"
    w[1279]="68e8ff54";w[1282]="08e8ff54";w[1283]="44000014";w[1288]="42e7ff54"
    w[1296]="51e6ffb4";w[1299]="e8e5ff54";w[1302]="88e5ff54";w[1303]="3c000014"
    w[1310]="82e4ff54";w[1330]="01e2ff54";w[1333]="fe0740f9";w[1341]="a3e0ff54"
    w[1670]="10f3ffb4";w[1672]="b5ffff17";w[1687]="43f7ff54"
    w[1694]="10f0ffb4";w[1695]="b2ffff17"
}
  /^; 0 lseek/{on=1} !on||/^;/{next}
  {sub(/;.*/,""); for(i=1;i<=NF;i++){
   if(n==76)print "; 156 bounded unsigned varint"
   if(n==1244)print "; 170 raw Snappy through the exact input and output ends"
   if(n==1664)print "; 277 literal and overlapping history copies"
   if((n>=76&&n<90)||(n>=1244&&n<1351)||n>=1664)print ((n in w)?w[n]:$i)
   n+=length($i)/8}}
   END{if(n!=1696)exit 2}' ../table-v1.hex
